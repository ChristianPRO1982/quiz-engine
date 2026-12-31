"""Transactional operations for game preparation."""

import logging
from dataclasses import dataclass
from datetime import timedelta
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from quiz_engine.contracts.preparation import (
    ConfigurationCorrectionRequest,
    ConfigurationDescription,
    ConfigurationIssue,
    ConfigurationValidation,
    StageConfiguration,
    TimerConfiguration,
)
from quiz_engine.preparation.models import (
    Account,
    AccountRole,
    Game,
    GameContributor,
    GameEditLock,
    GameFavorite,
    GameGroupGrant,
    GameStage,
    Group,
    GroupMembership,
    PluginCatalog,
    PluginInstallation,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.version_compatibility import (
    VersionChange,
    classify_version_change,
)

logger = logging.getLogger(__name__)


def initial_stage_values(
    description: ConfigurationDescription,
    values: dict,
    *,
    family: str,
    is_exam: bool,
    default_duration_seconds: int,
) -> tuple[dict, frozenset[str]]:
    """Apply missing defaults without changing values supplied by the creator."""
    effective, hidden = description.effective_values(values, use_defaults=True)
    for field in description.fields:
        if field.option == "timer" and field.id not in effective:
            effective[field.id] = TimerConfiguration.initial(
                family,
                is_exam=is_exam,
                default_duration_seconds=default_duration_seconds,
                allows_answer_changes=field.allows_answer_changes is True,
                advances_when_all_answered=field.advances_when_all_answered is True,
            ).to_transport_dict()
        elif field.option in {"contest", "final_results"}:
            effective.setdefault(field.id, field.option == "contest")
    return effective, hidden


class AccessDenied(Exception):
    pass


class Locked(Exception):
    def __init__(self, remaining_seconds: int):
        self.remaining_seconds = remaining_seconds
        super().__init__(f"Game is locked for {remaining_seconds} seconds.")


def game_readiness(
    game: Game,
    catalog: dict[str, PluginCatalog],
    registry: PreparationRegistry | None = None,
) -> str:
    """Calculate the preparation status without interpreting plugin data."""
    for stage in game.stages:
        plugin = catalog.get(stage.plugin_id)
        if plugin is None or not plugin.available or not plugin.validated:
            return "unavailable"
    for stage in game.stages:
        plugin = catalog[stage.plugin_id]
        if (
            stage.verification_state != "valid"
            or stage.verified_plugin_version != plugin.version
        ):
            return "needs_attention"
    if registry is not None and misplaced_final_stages(game, registry):
        return "needs_attention"
    return "valid"


def stage_compatibility_allows_launch(
    stage: GameStage, plugin: PluginCatalog | None
) -> bool:
    """Check plugin availability and the compatibility of one saved stage."""
    if plugin is None or not plugin.available or not plugin.validated:
        return False
    if stage.verification_state == "valid":
        return stage.verified_plugin_version == plugin.version
    if stage.verification_state != "pending":
        return False
    if (
        stage.compatibility_blocking is not False
        or stage.verified_plugin_version is None
    ):
        return False
    try:
        return (
            classify_version_change(stage.verified_plugin_version, plugin.version)
            == VersionChange.COMPATIBLE
        )
    except ValueError:
        return False


def game_plugin_compatibility_allows_launch(
    game: Game, catalog: dict[str, PluginCatalog], registry: PreparationRegistry
) -> bool:
    """Evaluate plugin-related launch conditions, not all session permissions."""
    return all(
        stage_compatibility_allows_launch(stage, catalog.get(stage.plugin_id))
        for stage in game.stages
    ) and not misplaced_final_stages(game, registry)


def misplaced_final_stages(game: Game, registry: PreparationRegistry) -> list[UUID]:
    """Return stages configured for a final restitution that have a successor."""
    result = []
    ordered = sorted(game.stages, key=lambda stage: stage.position)
    for stage in ordered[:-1]:
        declaration = registry.declarations.get(stage.plugin_id)
        if declaration is not None and any(
            field.option == "final_results"
            and stage.configuration["values"].get(field.id) is True
            for field in declaration.configuration.fields
        ):
            result.append(stage.id)
    return result


def create_game(
    session: Session,
    actor_id: UUID,
    title: str,
    *,
    owner_group_id: int | None = None,
    is_public: bool = False,
) -> Game:
    """Create a game owned by the account or by one of its groups."""
    title = title.strip()
    if not title:
        raise ValueError("Game title is required")
    if session.get(Account, actor_id) is None:
        raise AccessDenied("Account not found")
    if owner_group_id is not None:
        member = session.get(GroupMembership, (owner_group_id, actor_id))
        if member is None:
            raise AccessDenied("Group membership required")
        if not is_public and not member.is_group_admin:
            raise AccessDenied("Only group administrators may choose confidentiality")
    game = Game(
        owner_id=actor_id if owner_group_id is None else None,
        owner_group_id=owner_group_id,
        title=title,
        is_public=is_public,
    )
    session.add(game)
    session.flush()
    return game


def membership_context(session: Session, actor_id: UUID, shared_groups: bool):
    if not shared_groups:
        return GroupMembership.__table__, actor_id
    member_id = session.scalar(
        sa.select(Account.shared_user_id).where(Account.id == actor_id)
    )
    membership = sa.table(
        "g_group_user",
        sa.column("group_id"),
        sa.column("member_id"),
        sa.column("is_group_admin"),
        schema="common",
    )
    return membership, member_id


def owner_group_membership(
    session: Session, game: Game, actor_id: UUID, *, shared_groups: bool = False
) -> tuple[bool, bool]:
    if game.owner_group_id is None:
        return False, False
    table, member_id = membership_context(session, actor_id, shared_groups)
    admin = session.scalar(
        sa.select(table.c.is_group_admin).where(
            table.c.group_id == game.owner_group_id, table.c.member_id == member_id
        )
    )
    return admin is not None, admin is True


def manages_game(session: Session, game: Game, actor_id: UUID) -> bool:
    return (
        game.owner_id == actor_id or owner_group_membership(session, game, actor_id)[1]
    )


def public_game():
    open_owner = sa.exists().where(
        Group.group_id == Game.owner_group_id, Group.status == "open"
    )
    return sa.and_(Game.is_public, sa.or_(Game.owner_id.is_not(None), open_owner))


def catalog_game_access(
    actor_id: UUID | None,
    *,
    moderator: bool,
    membership=GroupMembership.__table__,
    member_id: UUID | None = None,
):
    if actor_id is None:
        return sa.false()
    if moderator:
        return sa.true()
    if membership is GroupMembership.__table__:
        member_id = actor_id
    group_ids = sa.select(membership.c.group_id).where(
        membership.c.member_id == member_id
    )
    contributor = sa.exists().where(
        GameContributor.game_id == Game.id, GameContributor.account_id == actor_id
    )
    group_grant = sa.exists().where(
        GameGroupGrant.game_id == Game.id, GameGroupGrant.group_id.in_(group_ids)
    )
    return sa.or_(
        Game.owner_id == actor_id,
        Game.owner_group_id.in_(group_ids),
        sa.and_(Game.owner_id.is_not(None), contributor),
        sa.and_(Game.owner_group_id.is_not(None), group_grant),
    )


def catalog_visibility(actor_id: UUID | None, *, moderator: bool):
    return sa.or_(public_game(), catalog_game_access(actor_id, moderator=moderator))


def catalog_page(
    session: Session,
    actor_id: UUID | None,
    *,
    moderator: bool,
    favorites_only: bool,
    group_id: int | None,
    query: str,
    sort: str,
    page: int,
) -> dict:
    favorite = sa.exists().where(
        GameFavorite.game_id == Game.id, GameFavorite.account_id == actor_id
    )
    statement = sa.select(
        Game.id,
        Game.title,
        Game.description,
        Game.like_count,
        favorite.label("favorite"),
        sa.true().label("can_open"),
    ).where(catalog_visibility(actor_id, moderator=moderator))
    if favorites_only:
        if actor_id is None:
            raise AccessDenied("Authentication required")
        statement = statement.where(favorite)
    if group_id is not None:
        if (
            actor_id is None
            or session.get(GroupMembership, (group_id, actor_id)) is None
        ):
            raise AccessDenied("Group membership required")
        statement = statement.where(
            sa.or_(
                Game.owner_group_id == group_id,
                sa.exists().where(
                    Game.owner_group_id.is_not(None),
                    GameGroupGrant.game_id == Game.id,
                    GameGroupGrant.group_id == group_id,
                ),
            )
        )
    if query := query.strip():
        statement = statement.where(
            sa.or_(
                Game.title.icontains(query, autoescape=True),
                Game.description.icontains(query, autoescape=True),
            )
        )
    title = sa.func.lower(Game.title)
    likes = Game.like_count.desc()
    order = (title, likes) if sort == "title" else (likes, title)
    rows = (
        session.execute(
            statement.order_by(*order, Game.id).offset((page - 1) * 50).limit(51)
        )
        .mappings()
        .all()
    )
    return {"items": [dict(row) for row in rows[:50]], "has_next": len(rows) > 50}


def set_contributor(
    session: Session,
    game_id: UUID,
    actor_id: UUID,
    contributor_id: UUID,
    *,
    enabled: bool,
    permission: str = "contribute",
) -> None:
    """Set an individual grant, including revocation of a legacy grant."""
    game = session.get(Game, game_id, with_for_update=True)
    if game is None:
        raise LookupError("Game not found")
    moderator = session.get(AccountRole, (actor_id, "moderator")) is not None
    if not manages_game(session, game, actor_id) and not (
        moderator and game.owner_id is not None
    ):
        raise AccessDenied("Only the owner or a moderator may manage individual grants")
    if enabled and (game.owner_id is None or contributor_id == game.owner_id):
        raise ValueError("This game cannot be shared with this account")
    if session.get(Account, contributor_id) is None:
        raise LookupError("Contributor account not found")
    if enabled:
        session.execute(
            insert(GameContributor)
            .values(game_id=game_id, account_id=contributor_id, permission=permission)
            .on_conflict_do_update(
                index_elements=[GameContributor.game_id, GameContributor.account_id],
                set_={"permission": permission},
            )
        )
    else:
        session.execute(
            sa.delete(GameContributor).where(
                GameContributor.game_id == game_id,
                GameContributor.account_id == contributor_id,
            )
        )
    session.flush()


def list_games(
    session: Session, actor_id: UUID, *, shared_groups: bool = False
) -> list[Game]:
    """List games the account owns or can access through a grant."""
    membership, member_id = membership_context(session, actor_id, shared_groups)
    statement = (
        sa.select(Game)
        .where(
            catalog_game_access(
                actor_id, moderator=False, membership=membership, member_id=member_id
            )
        )
        .options(selectinload(Game.stages))
        .order_by(Game.title, Game.id)
    )
    return list(session.scalars(statement))


@dataclass(frozen=True)
class GamePermissions:
    read: bool = False
    write: bool = False
    administer: bool = False
    moderate: bool = False


def game_permissions(
    session: Session, game: Game, actor_id: UUID | None, *, shared_groups: bool = False
) -> GamePermissions:
    public = game.is_public and (
        game.owner_group_id is None
        or session.get(Group, game.owner_group_id).status == "open"
    )
    if actor_id is None:
        return GamePermissions(read=public)
    member, group_admin = owner_group_membership(
        session, game, actor_id, shared_groups=shared_groups
    )
    administer = game.owner_id == actor_id or group_admin
    moderate = session.get(AccountRole, (actor_id, "moderator")) is not None
    if administer or moderate:
        return GamePermissions(
            read=True, write=True, administer=administer, moderate=moderate
        )

    if game.owner_id is not None:
        grant = session.get(GameContributor, (game.id, actor_id))
        permission = grant.permission if grant else None
    elif member:
        permission = "contribute"
    else:
        membership, member_id = membership_context(session, actor_id, shared_groups)
        permission = session.scalar(
            sa.select(GameGroupGrant.permission)
            .join(membership, membership.c.group_id == GameGroupGrant.group_id)
            .where(
                GameGroupGrant.game_id == game.id,
                membership.c.member_id == member_id,
            )
            .order_by((GameGroupGrant.permission == "contribute").desc())
            .limit(1)
        )
    return GamePermissions(
        read=public or permission is not None,
        write=permission == "contribute" and not game.editorially_validated,
    )


def game_for_actor(
    session: Session,
    game_id: UUID,
    actor_id: UUID | None,
    *,
    write: bool = False,
    shared_groups: bool = False,
) -> Game:
    statement = (
        sa.select(Game).where(Game.id == game_id).options(selectinload(Game.stages))
    )
    if write:
        statement = statement.with_for_update()
    game = session.scalar(statement)
    if game is None:
        raise LookupError("Game not found")
    permissions = game_permissions(session, game, actor_id, shared_groups=shared_groups)
    if not (permissions.write if write else permissions.read):
        raise AccessDenied("Game access denied")
    return game


def acquire_lock(
    session: Session, game: Game, actor_id: UUID, *, timeout: int = 600
) -> None:
    # Serialize creation of the first lock as well as updates to existing locks.
    session.execute(sa.select(Game.id).where(Game.id == game.id).with_for_update())
    now = session.scalar(sa.select(sa.func.clock_timestamp()))
    lock = session.get(GameEditLock, game.id, with_for_update=True)
    if lock is not None and lock.holder_id != actor_id:
        remaining = (
            lock.last_activity_at + timedelta(seconds=timeout) - now
        ).total_seconds()
        if remaining > 0 and game_permissions(session, game, lock.holder_id).write:
            raise Locked(int(remaining) + 1)
    if lock is None:
        lock = GameEditLock(game_id=game.id, holder_id=actor_id, last_activity_at=now)
        session.add(lock)
    else:
        lock.holder_id = actor_id
        lock.last_activity_at = now
    session.flush()


def require_lock(session: Session, game: Game, actor_id: UUID, *, timeout: int = 600):
    now = session.scalar(sa.select(sa.func.clock_timestamp()))
    lock = session.get(GameEditLock, game.id, with_for_update=True)
    if (
        lock is None
        or lock.holder_id != actor_id
        or lock.last_activity_at + timedelta(seconds=timeout) <= now
    ):
        raise AccessDenied("A valid editing lock is required")
    lock.last_activity_at = now


def release_lock(session: Session, game: Game, actor_id: UUID) -> None:
    lock = session.get(GameEditLock, game.id, with_for_update=True)
    if lock is not None and lock.holder_id == actor_id:
        session.delete(lock)


def synchronize_catalog(session: Session, registry: PreparationRegistry) -> None:
    # Keep simultaneous workers from interleaving their catalog scans.
    session.execute(
        sa.text("SELECT pg_advisory_xact_lock(hashtext(:key))"),
        {"key": "quiz_engine.preparation.plugin_catalog"},
    )
    session.execute(sa.delete(PluginInstallation))
    session.execute(sa.update(PluginCatalog).values(available=False))
    for declaration in registry.declarations.values():
        previous = session.get(PluginCatalog, declaration.id)
        if previous is not None and previous.version != declaration.version:
            change = classify_version_change(previous.version, declaration.version)
            if change != VersionChange.UNCHANGED:
                stages = session.scalars(
                    sa.select(GameStage)
                    .where(GameStage.plugin_id == declaration.id)
                    .with_for_update()
                )
                for stage in stages:
                    already_blocking = (
                        stage.compatibility_blocking
                        or stage.verification_state == "invalid"
                        or stage.verified_plugin_version is None
                    )
                    stage.compatibility_blocking = (
                        change == VersionChange.BLOCKING or already_blocking
                    )
                    stage.verification_state = "pending"

        statement = insert(PluginCatalog).values(
            plugin_id=declaration.id,
            version=declaration.version,
            family=declaration.family,
            available=True,
        )
        session.execute(
            statement.on_conflict_do_update(
                index_elements=[PluginCatalog.plugin_id],
                set_={
                    "version": declaration.version,
                    "family": declaration.family,
                    "available": True,
                },
            )
        )
        session.execute(
            insert(PluginInstallation).values(
                plugin_id=declaration.id,
                version=declaration.version,
                family=declaration.family,
            )
        )


def save_stage(
    session: Session,
    game: Game,
    registry: PreparationRegistry,
    plugin_id: str,
    values: dict,
    stage_id: UUID | None = None,
    *,
    default_duration_seconds: int = 30,
) -> GameStage:
    plugin = registry.plugins.get(plugin_id)
    declaration = registry.declarations.get(plugin_id)
    catalog = session.get(PluginCatalog, plugin_id)
    stage = next((item for item in game.stages if item.id == stage_id), None)
    if stage_id is not None and stage is None:
        raise LookupError("Stage not found")
    if stage is not None and stage.plugin_id != plugin_id:
        raise ValueError("A stage cannot change plugins.")
    if (
        plugin is None
        or declaration is None
        or catalog is None
        or not catalog.available
    ):
        if stage is None:
            raise ValueError("Plugin unavailable")
        stage.configuration = StageConfiguration(values).to_transport_dict()
        stage.verification_state = "pending"
        stage.compatibility_blocking = True
        stage.verified_plugin_version = None
        stage.issues = []
        session.flush()
        return stage
    if stage is None and not catalog.validated:
        raise AccessDenied("Plugin has not been validated")
    configuration = StageConfiguration(values)
    unchanged_old_configuration = (
        stage is not None
        and stage.configuration == configuration.to_transport_dict()
        and stage.configuration_plugin_version != declaration.version
    )
    plugin_failed = False
    try:
        description = registry.call(
            plugin_id, lambda: plugin.describe_configuration(configuration)
        )
        description.validate_choice_sources(registry.choice_sources)
        if stage is None:
            effective, _ = initial_stage_values(
                description,
                configuration.values,
                family=declaration.family,
                is_exam=game.game_mode == "exam",
                default_duration_seconds=default_duration_seconds,
            )
        else:
            effective, _ = description.effective_values(configuration.values)
        configuration = StageConfiguration(effective)
        if (
            stage is not None
            and stage.configuration == configuration.to_transport_dict()
            and stage.verified_plugin_version == declaration.version
            and stage.verification_state != "pending"
        ):
            return stage
        result = description.validate(configuration.values, registry.choice_sources)
        if not result.errors:
            result = registry.call(
                plugin_id, lambda: plugin.validate_configuration(configuration)
            )
            result = ConfigurationValidation.from_transport_dict(
                result.to_transport_dict()
            )
        if result.errors and unchanged_old_configuration:
            correct = getattr(plugin, "propose_configuration_correction", None)
            if callable(correct):
                request = ConfigurationCorrectionRequest(
                    previous_version=stage.configuration_plugin_version,
                    configuration=configuration,
                )
                proposal = registry.call(plugin_id, lambda: correct(request))
                if proposal is not None:
                    candidate = StageConfiguration(proposal.values)
                    candidate_description = registry.call(
                        plugin_id, lambda: plugin.describe_configuration(candidate)
                    )
                    candidate_description.validate_choice_sources(
                        registry.choice_sources
                    )
                    effective, _ = candidate_description.effective_values(
                        candidate.values
                    )
                    candidate = StageConfiguration(effective)
                    checked = candidate_description.validate(
                        candidate.values, registry.choice_sources
                    )
                    if not checked.errors:
                        checked = ConfigurationValidation.from_transport_dict(
                            registry.call(
                                plugin_id,
                                lambda: plugin.validate_configuration(candidate),
                            ).to_transport_dict()
                        )
                    if not checked.errors:
                        configuration = candidate
                        result = checked
                    else:
                        result = checked
    except Exception:
        logger.exception("Verification failed for plugin %s", plugin_id)
        plugin_failed = True
        result = ConfigurationValidation(
            (ConfigurationIssue("plugin_error", "Plugin verification failed."),)
        )
    if unchanged_old_configuration and (result.errors or plugin_failed):
        configuration = StageConfiguration(values)
    if stage is None:
        stage = GameStage(
            game=game,
            plugin_id=plugin_id,
            position=len(game.stages),
            configuration={},
            configuration_plugin_version=declaration.version,
        )
        session.add(stage)
    stage.configuration = configuration.to_transport_dict()
    stage.compatibility_blocking = bool(result.errors) or plugin_failed
    if not unchanged_old_configuration or (not result.errors and not plugin_failed):
        stage.configuration_plugin_version = declaration.version
    stage.verified_plugin_version = None if plugin_failed else declaration.version
    stage.verification_state = (
        "pending" if plugin_failed else "invalid" if result.errors else "valid"
    )
    stage.issues = result.to_transport_dict()["errors"]
    session.flush()
    return stage


def reorder_stages(session: Session, game: Game, stage_ids: list[UUID]) -> None:
    by_id = {stage.id: stage for stage in game.stages}
    if len(stage_ids) != len(by_id) or set(stage_ids) != set(by_id):
        raise ValueError("Order must contain each stage exactly once.")
    for position, stage_id in enumerate(stage_ids):
        by_id[stage_id].position = position
    session.flush()


def remove_stage(session: Session, game: Game, stage_id: UUID) -> None:
    stage = next((item for item in game.stages if item.id == stage_id), None)
    if stage is None:
        raise LookupError("Stage not found")
    game.stages.remove(stage)
    for position, remaining in enumerate(sorted(game.stages, key=lambda x: x.position)):
        remaining.position = position
    session.flush()
