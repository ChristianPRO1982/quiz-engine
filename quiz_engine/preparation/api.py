"""HTTP boundary for the standalone preparation engine."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from quiz_engine.contracts.preparation import StageConfiguration, TimerConfiguration
from quiz_engine.preparation import accounts, service
from quiz_engine.preparation.models import (
    Account,
    AccountCredentials,
    AccountProfile,
    AccountRecoveryRequest,
    AccountRole,
    Game,
    GameContributor,
    GameEditLock,
    GameFavorite,
    GameGroupGrant,
    GameStage,
    Group,
    GroupMembership,
    LocalAccess,
    PluginCatalog,
)
from quiz_engine.preparation.registry import PreparationRegistry

COOKIE = "qe_access"
Identifier = Annotated[str, Field(min_length=1, max_length=320)]
ACCESS_DURATION = timedelta(hours=12)


def require_browser_header(request: Request) -> None:
    # A cross-origin HTML form cannot supply this header.
    if (
        request.method not in {"GET", "HEAD"}
        and request.headers.get("X-Quiz-Request") != "1"
    ):
        raise HTTPException(403, "invalid_request")


router = APIRouter(
    prefix="/api/preparation", dependencies=[Depends(require_browser_header)]
)


def database(request: Request) -> Iterator[Session]:
    engine = getattr(request.app.state, "preparation_engine", None)
    if engine is None:
        raise HTTPException(503, "database_unavailable")
    with Session(engine) as session:
        try:
            yield session
        except service.Locked as exc:
            raise HTTPException(
                409, {"code": "locked", "remaining": exc.remaining_seconds}
            ) from exc
        except service.AccessDenied as exc:
            raise HTTPException(403, "access_denied") from exc
        except LookupError as exc:
            raise HTTPException(404, "not_found") from exc
        except ValueError as exc:
            raise HTTPException(422, "invalid_values") from exc


Database = Annotated[Session, Depends(database)]


def token_digest(request: Request) -> str:
    return sha256(request.cookies.get(COOKIE, "").encode()).hexdigest()


def current_account(request: Request, db: Database) -> AccountProfile | None:
    access = db.get(LocalAccess, token_digest(request))
    if access is not None and access.expires_at > datetime.now(UTC):
        credentials = db.get(AccountCredentials, access.account_id)
        profile = db.get(AccountProfile, access.account_id)
        if (
            credentials is not None
            and profile is not None
            and profile.enabled
            and credentials.blocked_at is None
            and access.auth_version == credentials.auth_version
        ):
            return profile
    return None


def authenticated_account(
    actor: Annotated[AccountProfile | None, Depends(current_account)],
) -> AccountProfile:
    if actor is None:
        raise HTTPException(401, "authentication_required")
    return actor


OptionalActor = Annotated[AccountProfile | None, Depends(current_account)]
Actor = Annotated[AccountProfile, Depends(authenticated_account)]
Text = Annotated[str, Field(min_length=1, max_length=300)]
Secret = Annotated[str, Field(min_length=1, max_length=1024)]


class Registration(BaseModel):
    username: Text
    first_name: Text
    last_name: Text
    email: Annotated[str, Field(max_length=320)] | None = None
    password: Secret
    question_id: Annotated[int, Field(ge=1, le=5)]
    confirmed_question_id: int
    answer: Secret


class Login(BaseModel):
    identifier: Identifier
    password: Secret
    temporary: bool = False
    new_password: Secret | None = None


class GameInput(BaseModel):
    title: Text


class GameCreation(GameInput):
    owner_group_id: Annotated[int, Field(gt=0)] | None = None
    is_public: bool = True


class GameSettings(GameInput):
    session_label: Text
    description: str | None = None
    score_mode: Literal["score_default", "grade_default", "grade_only"]
    score_visibility: Literal["live_and_final", "final_only", "hidden", "forbidden"]
    allow_result_retention: bool = False
    allow_result_email: bool = False


class ProfileInput(BaseModel):
    username: Text
    first_name: Text
    last_name: Text
    email: Annotated[str, Field(max_length=320)] | None = None
    display_format: Literal["username", "first_name", "first_last", "last_first"]


class SecretQuestion(BaseModel):
    question_id: Annotated[int, Field(ge=1, le=5)]
    answer: Secret
    confirmed_answer: Secret


class RecoveryInput(BaseModel):
    identifier: Identifier
    answer: Secret
    new_password: Secret


class StageInput(BaseModel):
    plugin_id: Text
    values: dict[str, Any]


def is_moderator(db: Session, actor: AccountProfile) -> bool:
    return db.get(AccountRole, (actor.account_id, "moderator")) is not None


@router.post("/accounts", status_code=201)
def register(data: Registration, db: Database) -> None:
    if data.question_id != data.confirmed_question_id:
        raise HTTPException(422, "confirm_question")
    accounts.create_local_account(
        db, **data.model_dump(exclude={"confirmed_question_id"})
    )
    db.commit()


@router.post("/login")
def login(data: Login, request: Request, response: Response, db: Database) -> None:
    profile = accounts.find_local_account(db, data.identifier)
    if profile is None:
        raise HTTPException(401, "login_failed")
    now = datetime.now(UTC)
    if data.temporary and data.new_password:
        result = accounts.change_temporary_password(
            db, profile.account_id, data.password, data.new_password, now=now
        )
    else:
        result = accounts.verify_password(
            db, profile.account_id, data.password, temporary=data.temporary, now=now
        )
    if result == accounts.AuthenticationResult.PASSWORD_CHANGE_REQUIRED:
        db.commit()
        raise HTTPException(409, "password_change_required")
    if result != accounts.AuthenticationResult.ACCEPTED:
        db.commit()
        raise HTTPException(401, "login_failed")
    credentials = db.get(AccountCredentials, profile.account_id)
    previous = db.get(LocalAccess, token_digest(request))
    if previous is not None:
        db.delete(previous)
    token = token_urlsafe(32)
    db.add(
        LocalAccess(
            token_digest=sha256(token.encode()).hexdigest(),
            account_id=profile.account_id,
            auth_version=credentials.auth_version,
            expires_at=now + ACCESS_DURATION,
        )
    )
    db.commit()
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(ACCESS_DURATION.total_seconds()),
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
    )


@router.post("/logout")
def logout(request: Request, response: Response, db: Database) -> None:
    access = db.get(LocalAccess, token_digest(request))
    if access is not None:
        db.delete(access)
        db.commit()
    response.delete_cookie(COOKIE)


@router.get("/me")
def me(actor: Actor, db: Database) -> dict:
    return {"name": accounts.display_name(actor), "moderator": is_moderator(db, actor)}


def stage_data(stage: GameStage) -> dict:
    return {
        "id": stage.id,
        "plugin_id": stage.plugin_id,
        "position": stage.position,
        "values": stage.configuration["values"],
        "state": stage.verification_state,
        "issues": stage.issues,
    }


def game_data(
    game: Game, catalog: dict[str, PluginCatalog], registry: PreparationRegistry
) -> dict:
    return {
        "id": game.id,
        "title": game.title,
        "settings": {key: getattr(game, key) for key in GameSettings.model_fields},
        "state": service.game_readiness(game, catalog, registry),
        "stages": [stage_data(stage) for stage in game.stages],
        "misplaced_final_stages": service.misplaced_final_stages(game, registry),
    }


def plugin_catalog(db: Session) -> dict[str, PluginCatalog]:
    return {entry.plugin_id: entry for entry in db.scalars(select(PluginCatalog))}


@router.get("/catalog")
def catalog_games(
    actor: OptionalActor,
    db: Database,
    query: Annotated[str, Query(max_length=300)] = "",
    scope: Literal["all", "favorites", "group"] = "all",
    group_id: Annotated[int | None, Query(gt=0)] = None,
    sort: Literal["likes", "title"] = "likes",
    page: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
) -> dict:
    if (scope == "group") != (group_id is not None):
        raise HTTPException(422, "invalid_values")
    return service.catalog_page(
        db,
        actor.account_id if actor else None,
        moderator=actor is not None and is_moderator(db, actor),
        favorites_only=scope == "favorites",
        group_id=group_id,
        query=query,
        sort=sort,
        page=page,
    )


@router.put("/games/{game_id}/favorite", status_code=204)
def favorite_game(game_id: UUID, enabled: bool, actor: Actor, db: Database) -> Response:
    visible_game = db.scalar(
        select(Game.id).where(
            Game.id == game_id,
            service.catalog_visibility(
                actor.account_id, moderator=is_moderator(db, actor)
            ),
        )
    )
    if visible_game is None:
        raise HTTPException(404, "not_found")
    if enabled:
        db.execute(
            insert(GameFavorite)
            .values(account_id=actor.account_id, game_id=game_id)
            .on_conflict_do_nothing()
        )
    else:
        favorite = db.get(GameFavorite, (actor.account_id, game_id))
        if favorite is not None:
            db.delete(favorite)
    db.commit()
    return Response(status_code=204)


@router.get("/games")
def games(request: Request, actor: Actor, db: Database) -> list[dict]:
    catalog = plugin_catalog(db)
    return [
        game_data(game, catalog, request.app.state.preparation_registry)
        for game in service.list_games(db, actor.account_id)
    ]


@router.post("/games", status_code=201)
def new_game(data: GameCreation, request: Request, actor: Actor, db: Database) -> dict:
    game = service.create_game(
        db,
        actor.account_id,
        data.title,
        owner_group_id=data.owner_group_id,
        is_public=data.is_public,
    )
    payload = game_data(game, {}, request.app.state.preparation_registry)
    db.commit()
    return payload


@router.get("/games/{game_id}")
def read_game(game_id: UUID, request: Request, actor: Actor, db: Database) -> dict:
    game = service.game_for_actor(db, game_id, actor.account_id)
    return {
        **game_data(game, plugin_catalog(db), request.app.state.preparation_registry),
        "owner": service.manages_game(db, game, actor.account_id),
        "session_labels": list(request.app.state.session_labels),
    }


@router.get("/plugins")
def plugins(request: Request, actor: Actor, db: Database) -> list[dict]:
    registry = request.app.state.preparation_registry
    return [
        {
            **entry.to_transport_dict(),
            "available": row.available,
            "validated": row.validated,
        }
        for row in plugin_catalog(db).values()
        if (entry := registry.declarations.get(row.plugin_id)) is not None
    ]


@router.put("/plugins/{plugin_id}/validation")
def validate_plugin(
    plugin_id: str, validated: bool, actor: Actor, db: Database
) -> None:
    if not is_moderator(db, actor):
        raise HTTPException(403, "access_denied")
    entry = db.get(PluginCatalog, plugin_id, with_for_update=True)
    if entry is None or not entry.available:
        raise HTTPException(404, "not_found")
    entry.validated = validated
    db.commit()


@router.post("/games/{game_id}/plugins/describe")
def describe(
    game_id: UUID, data: StageInput, request: Request, actor: Actor, db: Database
) -> dict:
    game = service.game_for_actor(db, game_id, actor.account_id)
    registry = request.app.state.preparation_registry
    plugin = registry.plugins.get(data.plugin_id)
    row = db.get(PluginCatalog, data.plugin_id)
    if plugin is None or row is None or not row.available:
        raise HTTPException(404, "not_found")
    try:
        configuration = StageConfiguration(data.values)
        description = registry.call(
            data.plugin_id, lambda: plugin.describe_configuration(configuration)
        )
        description.validate_choice_sources(registry.choice_sources)
    except Exception as exc:
        raise HTTPException(502, "plugin_error") from exc
    values, hidden = description.effective_values(data.values, use_defaults=True)
    for field in description.fields:
        if field.option == "timer" and field.id not in values:
            values[field.id] = TimerConfiguration.initial(
                row.family,
                is_exam=game.score_mode != "score_default",
                default_duration_seconds=request.app.state.timer_default_seconds,
            ).to_transport_dict()
        if field.option in {"contest", "final_results"}:
            values.setdefault(field.id, field.option == "contest")
    fields = description.to_transport_dict()["fields"]
    for field in fields:
        if source := field.pop("choice_source", None):
            field["choices"] = list(registry.choice_sources[source])
    return {
        "fields": fields,
        "values": values,
        "hidden": sorted(hidden),
    }


@router.post("/games/{game_id}/lock")
def lock_game(game_id: UUID, request: Request, actor: Actor, db: Database) -> dict:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    duration = lock_duration(request)
    service.acquire_lock(db, game, actor.account_id, timeout=duration)
    db.commit()
    return {"remaining": duration}


@router.delete("/games/{game_id}/lock")
def unlock_game(game_id: UUID, actor: Actor, db: Database) -> None:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    service.release_lock(db, game, actor.account_id)
    db.commit()


@router.post("/games/{game_id}/stages")
@router.put("/games/{game_id}/stages/{stage_id}")
def save_stage(
    game_id: UUID,
    data: StageInput,
    request: Request,
    actor: Actor,
    db: Database,
    stage_id: UUID | None = None,
) -> dict:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    service.require_lock(db, game, actor.account_id, timeout=lock_duration(request))
    stage = service.save_stage(
        db,
        game,
        request.app.state.preparation_registry,
        data.plugin_id,
        data.values,
        stage_id,
    )
    verify_pending(db, game, request, skip=stage.id)
    payload = stage_data(stage)
    db.commit()
    return payload


@router.delete("/games/{game_id}/stages/{stage_id}")
def delete_stage(
    game_id: UUID, stage_id: UUID, request: Request, actor: Actor, db: Database
) -> None:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    service.require_lock(db, game, actor.account_id, timeout=lock_duration(request))
    service.remove_stage(db, game, stage_id)
    db.commit()


@router.put("/games/{game_id}/stage-order")
def order_stages(
    game_id: UUID, stage_ids: list[UUID], request: Request, actor: Actor, db: Database
) -> None:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    service.require_lock(db, game, actor.account_id, timeout=lock_duration(request))
    service.reorder_stages(db, game, stage_ids)
    db.commit()


def lock_duration(request: Request) -> int:
    return request.app.state.edit_lock_seconds


@router.patch("/games/{game_id}")
def update_game(
    game_id: UUID, data: GameSettings, request: Request, actor: Actor, db: Database
) -> dict:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    service.require_lock(db, game, actor.account_id, timeout=lock_duration(request))
    if (
        not data.title.strip()
        or data.allow_result_email
        and not data.allow_result_retention
    ):
        raise HTTPException(422, "invalid_values")
    if data.session_label not in request.app.state.session_labels and (
        data.session_label != game.session_label
    ):
        raise HTTPException(422, "invalid_values")
    if data.score_mode == "grade_only":
        data.score_visibility = "forbidden"
    for key, value in data.model_dump().items():
        setattr(game, key, value.strip() if key == "title" else value)
    verify_pending(db, game, request)
    result = game_data(game, plugin_catalog(db), request.app.state.preparation_registry)
    db.commit()
    return result


@router.post("/account-lookup")
def account_lookup(data: dict[str, Identifier], db: Database) -> dict:
    profile = accounts.find_local_account(db, data.get("identifier", ""))
    credentials = (
        db.get(AccountCredentials, profile.account_id, with_for_update=True)
        if profile
        else None
    )
    if profile is None or credentials is None or not profile.enabled:
        raise HTTPException(404, "not_found")
    accounts.expire_temporary_password(credentials, datetime.now(UTC))
    result = {
        "temporary": credentials.temporary_password_hash is not None,
        "blocked": credentials.blocked_at is not None,
        "question_id": credentials.question_id
        if credentials.blocked_at is None
        else None,
    }
    db.commit()
    return result


@router.post("/recover")
def recover(data: RecoveryInput, db: Database) -> None:
    profile = accounts.find_local_account(db, data.identifier)
    if profile is None:
        raise HTTPException(401, "recovery_failed")
    result = accounts.recover_password(
        db, profile.account_id, data.answer, data.new_password, now=datetime.now(UTC)
    )
    db.commit()
    if result != accounts.AuthenticationResult.ACCEPTED:
        raise HTTPException(401, "recovery_failed")


@router.post("/recovery-request")
def recovery_request(data: dict[str, Identifier], db: Database) -> None:
    profile = accounts.find_local_account(db, data.get("identifier", ""))
    if profile is not None and profile.enabled:
        accounts.request_recovery(db, profile.account_id)
        db.commit()


@router.get("/profile")
def profile(actor: Actor) -> dict:
    return {key: getattr(actor, key) for key in ProfileInput.model_fields}


@router.put("/profile")
def update_profile(data: ProfileInput, actor: Actor, db: Database) -> None:
    db.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:key))"),
        {"key": "quiz_engine.local_account_identifiers"},
    )
    values = data.model_dump()
    for key in ("username", "first_name", "last_name"):
        values[key] = values[key].strip()
        if not values[key]:
            raise HTTPException(422, "invalid_values")
    values["email"] = (values["email"] or "").strip() or None
    identifiers = [values["username"]]
    if values["email"]:
        identifiers.append(values["email"])
    for identifier in identifiers:
        found = accounts.find_local_account(db, identifier)
        if found is not None and found.account_id != actor.account_id:
            raise HTTPException(422, "invalid_values")
    if len(identifiers) == 2 and identifiers[0].lower() == identifiers[1].lower():
        raise HTTPException(422, "invalid_values")
    for key, value in values.items():
        setattr(actor, key, value)
    db.commit()


@router.put("/profile/secret")
def update_question(data: SecretQuestion, actor: Actor, db: Database) -> None:
    if data.answer != data.confirmed_answer:
        raise HTTPException(422, "invalid_values")
    credentials = db.get(AccountCredentials, actor.account_id, with_for_update=True)
    credentials.question_id = data.question_id
    credentials.answer_hash = accounts.hash_credential(data.answer)
    credentials.answer_failures = 0
    credentials.answer_pause_until = None
    db.commit()


@router.delete("/profile")
def delete_profile(
    data: dict[str, Secret], actor: Actor, db: Database, response: Response
) -> None:
    result = accounts.verify_password(
        db,
        actor.account_id,
        data.get("password", ""),
        temporary=False,
        now=datetime.now(UTC),
    )
    if result != accounts.AuthenticationResult.ACCEPTED:
        db.commit()
        raise HTTPException(401, "login_failed")
    db.delete(db.get(Account, actor.account_id))
    db.commit()
    response.delete_cookie(COOKIE)


def require_moderator(db: Session, actor: AccountProfile) -> None:
    if not is_moderator(db, actor):
        raise HTTPException(403, "access_denied")


def recovery_accounts():
    return (
        select(AccountProfile, AccountCredentials)
        .join(
            AccountCredentials,
            AccountProfile.account_id == AccountCredentials.account_id,
        )
        .outerjoin(
            AccountRecoveryRequest,
            AccountProfile.account_id == AccountRecoveryRequest.account_id,
        )
        .where(
            AccountProfile.enabled,
            or_(
                AccountCredentials.blocked_at.is_not(None),
                AccountRecoveryRequest.account_id.is_not(None),
            ),
        )
    )


@router.get("/moderation/indicators")
def moderation_indicators(actor: Actor, db: Database) -> dict[str, int]:
    require_moderator(db, actor)
    return dict(
        db.execute(
            select(
                select(func.count()).select_from(Game).scalar_subquery().label("games"),
                select(func.count())
                .select_from(pending_verification().subquery())
                .scalar_subquery()
                .label("pending_stages"),
                select(func.count())
                .select_from(recovery_accounts().subquery())
                .scalar_subquery()
                .label("recovery_accounts"),
                select(func.count())
                .select_from(PluginCatalog)
                .where(PluginCatalog.available, PluginCatalog.validated.is_(False))
                .scalar_subquery()
                .label("pending_plugins"),
            )
        )
        .mappings()
        .one()
    )


@router.get("/moderation/recovery")
def recovery_queue(actor: Actor, db: Database) -> list[dict]:
    require_moderator(db, actor)
    rows = db.execute(recovery_accounts())
    return [
        {
            "id": profile.account_id,
            "username": profile.username,
            "first_name": profile.first_name,
            "last_name": profile.last_name,
            "email": profile.email,
            "blocked_at": credential.blocked_at,
            "reason": credential.blocked_reason,
        }
        for profile, credential in rows
    ]


@router.post("/moderation/recovery/{account_id}")
def unblock(account_id: UUID, temporary: bool, actor: Actor, db: Database) -> dict:
    require_moderator(db, actor)
    password = accounts.moderate_recovery(
        db, account_id, actor.account_id, temporary=temporary, now=datetime.now(UTC)
    )
    db.commit()
    return {"temporary_password": password}


@router.post("/moderation/role")
def grant_moderation(data: dict[str, Text], actor: Actor, db: Database) -> None:
    require_moderator(db, actor)
    target = accounts.find_local_account(db, data.get("username", ""))
    if target is None or not target.enabled:
        raise HTTPException(404, "not_found")
    if db.get(AccountRole, (target.account_id, "moderator")) is None:
        db.add(AccountRole(account_id=target.account_id, role="moderator"))
        db.commit()


def game_owner(game_id: UUID, actor: AccountProfile, db: Session) -> Game:
    game = db.get(Game, game_id, with_for_update=True)
    if game is None:
        raise HTTPException(404, "not_found")
    if not service.manages_game(db, game, actor.account_id):
        raise HTTPException(403, "access_denied")
    return game


@router.put("/games/{game_id}/contributors")
def contributor(
    game_id: UUID, data: dict[str, Text], enabled: bool, actor: Actor, db: Database
) -> None:
    if not is_moderator(db, actor):
        game_owner(game_id, actor, db)
    target = accounts.find_local_account(db, data.get("username", ""))
    if target is None:
        raise HTTPException(404, "not_found")
    service.set_contributor(
        db, game_id, actor.account_id, target.account_id, enabled=enabled
    )
    db.commit()


@router.post("/games/{game_id}/transfer")
def transfer(game_id: UUID, data: dict[str, Text], actor: Actor, db: Database) -> None:
    game = game_owner(game_id, actor, db)
    target = accounts.find_local_account(db, data.get("username", ""))
    if target is None or not target.enabled:
        raise HTTPException(404, "not_found")
    if target.account_id == game.owner_id:
        raise HTTPException(422, "invalid_values")
    existing = db.get(GameContributor, (game_id, target.account_id))
    if existing is not None:
        db.delete(existing)
    existing_lock = db.get(GameEditLock, game_id, with_for_update=True)
    if existing_lock is not None:
        db.delete(existing_lock)
    game.owner_id = target.account_id
    game.owner_group_id = None
    db.commit()


@router.put("/games/{game_id}/groups/{group_id}")
def group_access(
    game_id: UUID,
    group_id: int,
    permission: Literal["read", "contribute", "none"],
    actor: Actor,
    db: Database,
) -> None:
    game_owner(game_id, actor, db)
    member = db.get(GroupMembership, (group_id, actor.account_id))
    grant = db.get(GameGroupGrant, (game_id, group_id))
    if permission == "none":
        if grant is not None:
            db.delete(grant)
    elif member is None:
        raise HTTPException(403, "access_denied")
    elif grant is None:
        db.add(
            GameGroupGrant(game_id=game_id, group_id=group_id, permission=permission)
        )
    else:
        grant.permission = permission
    db.commit()


@router.get("/groups")
def groups(actor: Actor, db: Database) -> list[dict]:
    rows = db.scalars(
        select(Group)
        .join(GroupMembership)
        .where(GroupMembership.member_id == actor.account_id)
        .order_by(func.lower(Group.name), Group.group_id)
    )
    return [{"id": group.group_id, "name": group.name} for group in rows]


@router.post("/groups", status_code=201)
def create_group(data: dict[str, Text], actor: Actor, db: Database) -> dict:
    name = data.get("name", "").strip()
    if not name:
        raise HTTPException(422, "invalid_values")
    db.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:key))"),
        {"key": "quiz_engine.local_group_names"},
    )
    if db.scalar(select(Group.group_id).where(func.lower(Group.name) == name.lower())):
        raise HTTPException(422, "invalid_values")
    group = Group(name=name)
    db.add(group)
    db.flush()
    db.add(
        GroupMembership(
            group_id=group.group_id, member_id=actor.account_id, is_group_admin=True
        )
    )
    db.commit()
    return {"id": group.group_id, "name": name}


@router.put("/groups/{group_id}/members")
def group_member(
    group_id: int, data: dict[str, Text], enabled: bool, actor: Actor, db: Database
) -> None:
    member = db.get(GroupMembership, (group_id, actor.account_id))
    if member is None or not member.is_group_admin:
        raise HTTPException(403, "access_denied")
    target = accounts.find_local_account(db, data.get("username", ""))
    if target is None:
        raise HTTPException(404, "not_found")
    if target.account_id == actor.account_id:
        raise HTTPException(422, "invalid_values")
    existing = db.get(GroupMembership, (group_id, target.account_id))
    if enabled and existing is None:
        db.add(GroupMembership(group_id=group_id, member_id=target.account_id))
    elif not enabled and existing is not None:
        db.delete(existing)
    db.commit()


@router.patch("/games/{game_id}/lock")
def renew_lock(game_id: UUID, request: Request, actor: Actor, db: Database) -> dict:
    game = service.game_for_actor(db, game_id, actor.account_id, write=True)
    timeout = lock_duration(request)
    service.require_lock(db, game, actor.account_id, timeout=timeout)
    db.commit()
    return {"remaining": timeout}


def verify_pending(
    db: Session, game: Game, request: Request, *, skip: UUID | None = None
) -> None:
    registry = request.app.state.preparation_registry
    for stage in game.stages:
        if stage.id != skip and stage.verification_state == "pending":
            service.save_stage(
                db,
                game,
                registry,
                stage.plugin_id,
                stage.configuration["values"],
                stage.id,
            )


@router.get("/moderation/games")
def moderation_games(
    request: Request,
    actor: Actor,
    db: Database,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    after: UUID | None = None,
) -> list[dict]:
    require_moderator(db, actor)
    query = select(Game).order_by(Game.id).limit(limit)
    if after is not None:
        query = query.where(Game.id > after)
    catalog = plugin_catalog(db)
    return [
        {
            "id": game.id,
            "title": game.title,
            "state": service.game_readiness(
                game, catalog, request.app.state.preparation_registry
            ),
        }
        for game in db.scalars(query)
    ]


def pending_verification():
    return (
        select(GameStage.id, GameStage.game_id)
        .join(PluginCatalog)
        .where(
            GameStage.verification_state == "pending",
            PluginCatalog.available,
            PluginCatalog.validated,
        )
    )


@router.post("/moderation/verify")
def recheck_games(
    request: Request,
    actor: Actor,
    db: Database,
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
    after: UUID | None = None,
) -> dict:
    require_moderator(db, actor)
    catalog = plugin_catalog(db)
    query = pending_verification().order_by(GameStage.id).limit(limit)
    if after is not None:
        query = query.where(GameStage.id > after)
    candidates = list(db.execute(query))
    processed = 0
    for stage_id, game_id in candidates:
        game = db.scalar(
            select(Game).where(Game.id == game_id).with_for_update(skip_locked=True)
        )
        if game is None:
            continue
        lock = db.get(GameEditLock, game.id)
        if lock is not None and lock.last_activity_at + timedelta(
            seconds=lock_duration(request)
        ) > datetime.now(UTC):
            continue
        stage = next((stage for stage in game.stages if stage.id == stage_id), None)
        if stage is None or stage.verification_state != "pending":
            continue
        plugin = catalog.get(stage.plugin_id)
        if plugin is None or not plugin.validated:
            continue
        service.save_stage(
            db,
            game,
            request.app.state.preparation_registry,
            stage.plugin_id,
            stage.configuration["values"],
            stage.id,
        )
        processed += 1
        db.commit()
    return {
        "processed": processed,
        "after": candidates[-1][0] if len(candidates) == limit else None,
    }
