"""Transactional operations for game preparation."""

from datetime import timedelta
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from quiz_engine.contracts.preparation import (
    ConfigurationIssue,
    ConfigurationValidation,
    StageConfiguration,
)
from quiz_engine.preparation.models import (
    Account,
    Game,
    GameContributor,
    GameEditLock,
    GameGroupGrant,
    GameStage,
    GroupMembership,
    PluginCatalog,
)
from quiz_engine.preparation.registry import PreparationRegistry


class AccessDenied(Exception):
    pass


class Locked(Exception):
    def __init__(self, remaining_seconds: int):
        self.remaining_seconds = remaining_seconds
        super().__init__(f"Game is locked for {remaining_seconds} seconds.")


def game_for_actor(
    session: Session,
    game_id: UUID,
    actor_id: UUID,
    *,
    write: bool = False,
    shared_groups: bool = False,
) -> Game:
    game = session.scalar(
        sa.select(Game)
        .where(Game.id == game_id)
        .options(selectinload(Game.stages))
        .with_for_update()
    )
    if game is None:
        raise LookupError("Game not found")
    if game.owner_id == actor_id:
        return game
    if session.get(GameContributor, (game_id, actor_id)) is not None:
        return game
    member_id = actor_id
    membership = GroupMembership.__table__
    if shared_groups:
        member_id = session.scalar(
            sa.select(Account.shared_user_id).where(Account.id == actor_id)
        )
        if member_id is None:
            raise AccessDenied("Shared identity is missing")
        membership = sa.table(
            "g_group_user",
            sa.column("group_id"),
            sa.column("member_id"),
            schema="common",
        )
    grant = session.scalar(
        sa.select(GameGroupGrant.permission)
        .join(membership, membership.c.group_id == GameGroupGrant.group_id)
        .where(
            GameGroupGrant.game_id == game_id,
            membership.c.member_id == member_id,
            *([GameGroupGrant.permission == "contribute"] if write else []),
        )
        .limit(1)
    )
    if grant is None:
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
        if remaining > 0:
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
    session.execute(sa.update(PluginCatalog).values(available=False))
    for declaration in registry.declarations.values():
        previous = session.get(PluginCatalog, declaration.id)
        if previous is not None and previous.version != declaration.version:
            session.execute(
                sa.update(GameStage)
                .where(GameStage.plugin_id == declaration.id)
                .values(verification_state="pending", verified_plugin_version=None)
            )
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


def save_stage(
    session: Session,
    game: Game,
    registry: PreparationRegistry,
    plugin_id: str,
    values: dict,
    stage_id: UUID | None = None,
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
        stage.verified_plugin_version = None
        stage.issues = []
        session.flush()
        return stage
    if stage is None and not catalog.validated:
        raise AccessDenied("Plugin has not been validated")
    configuration = StageConfiguration(values)
    plugin_failed = False
    try:
        description = plugin.describe_configuration(configuration)
        description.validate_choice_sources({})
        effective, _ = description.effective_values(configuration.values)
        configuration = StageConfiguration(effective)
        if (
            stage is not None
            and stage.configuration == configuration.to_transport_dict()
            and stage.verified_plugin_version == declaration.version
            and stage.verification_state != "pending"
        ):
            return stage
        result = description.validate(configuration.values)
        if not result.errors:
            result = plugin.validate_configuration(configuration)
            result = ConfigurationValidation.from_transport_dict(
                result.to_transport_dict()
            )
    except Exception:
        plugin_failed = True
        result = ConfigurationValidation(
            (ConfigurationIssue("plugin_error", "Plugin verification failed."),)
        )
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
