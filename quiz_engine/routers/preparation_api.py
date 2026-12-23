"""Authenticated endpoints for preparing games."""

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from auth.deps import get_current_user
from quiz_engine.contracts.preparation import StageConfiguration
from quiz_engine.middleware.session import get_session_data
from quiz_engine.preparation.account_state import expire_temporary_password
from quiz_engine.preparation.accounts import (
    AuthenticationResult,
    change_temporary_password,
    create_local_account,
    display_name,
    find_local_account,
    moderate_recovery,
    recover_password,
    request_recovery,
    resolve_authenticated_account,
    verify_password,
)
from quiz_engine.preparation.models import (
    AccountCredentials,
    AccountProfile,
    AccountRecoveryRequest,
    AccountRole,
    PluginCatalog,
)
from quiz_engine.preparation.service import (
    AccessDenied,
    Locked,
    acquire_lock,
    create_game,
    game_for_actor,
    list_games,
    release_lock,
    remove_stage,
    reorder_stages,
    require_lock,
    save_stage,
)

router = APIRouter(prefix="/api/preparation", tags=["preparation"])


class GameCreation(BaseModel):
    title: str = Field(min_length=1, max_length=300)


class StageInput(BaseModel):
    plugin_id: str
    values: dict


class StageOrder(BaseModel):
    stage_ids: list[UUID]


class AccountCreation(BaseModel):
    username: str = Field(min_length=1, max_length=200)
    first_name: str = Field(min_length=1, max_length=200)
    last_name: str = Field(min_length=1, max_length=200)
    email: str | None = Field(default=None, max_length=320)
    password: str = Field(min_length=1, max_length=1024)
    question_id: int = Field(ge=1, le=5)
    confirmed_question_id: int = Field(ge=1, le=5)
    answer: str = Field(min_length=1, max_length=1024)
    display_format: str = "username"


class LoginInput(BaseModel):
    identifier: str = Field(min_length=1, max_length=320)
    password: str = Field(min_length=1, max_length=1024)
    temporary: bool = False
    new_password: str | None = Field(default=None, min_length=1, max_length=1024)


class IdentifierInput(BaseModel):
    identifier: str = Field(min_length=1, max_length=320)


class RecoveryInput(IdentifierInput):
    answer: str = Field(min_length=1, max_length=1024)
    new_password: str = Field(min_length=1, max_length=1024)


class ModerationInput(BaseModel):
    temporary: bool = False


def _account(session: Session, request: Request):
    user = get_current_user(request)
    if user is None:
        return None
    account_id = resolve_authenticated_account(
        session, provider=user.auth_mode, subject=user.subject, now=datetime.now(UTC)
    )
    if account_id is not None and user.auth_mode == "local":
        version = get_session_data(request).get("local_auth_version")
        credentials = session.get(AccountCredentials, account_id)
        if (
            type(version) is not int
            or credentials is None
            or version != credentials.auth_version
        ):
            return None
    return account_id


def _engine(request: Request):
    engine = getattr(request.app.state, "preparation_engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Preparation is unavailable")
    return engine


def _game_data(game):
    return {"id": str(game.id), "title": game.title}


@router.post("/accounts", status_code=201)
def register_account(request: Request, payload: AccountCreation):
    _check_write(request)
    engine = _engine(request)
    if request.app.state.preparation_database_settings.users != "local":
        raise HTTPException(status_code=404, detail="Local accounts are unavailable")
    if payload.question_id != payload.confirmed_question_id:
        raise HTTPException(status_code=422, detail="Question confirmation differs")
    with Session(engine) as session, session.begin():
        try:
            account = create_local_account(
                session,
                username=payload.username,
                first_name=payload.first_name,
                last_name=payload.last_name,
                email=payload.email,
                password=payload.password,
                question_id=payload.question_id,
                answer=payload.answer,
                display_format=payload.display_format,
            )
            result = {"id": str(account.id)}
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return result


@router.post("/login")
def login_local(request: Request, payload: LoginInput):
    _check_write(request)
    if request.app.state.preparation_database_settings.users != "local":
        raise HTTPException(status_code=404, detail="Local accounts are unavailable")
    data = get_session_data(request)
    data.pop("auth_user", None)
    data.pop("local_auth_version", None)
    with Session(_engine(request)) as session, session.begin():
        profile = find_local_account(session, payload.identifier)
        if profile is None:
            result = AuthenticationResult.INCORRECT
        elif payload.temporary and payload.new_password is not None:
            result = change_temporary_password(
                session,
                profile.account_id,
                payload.password,
                payload.new_password,
                now=datetime.now(UTC),
            )
        else:
            result = verify_password(
                session,
                profile.account_id,
                payload.password,
                temporary=payload.temporary,
                now=datetime.now(UTC),
            )
        if result == AuthenticationResult.ACCEPTED:
            credentials = session.get(AccountCredentials, profile.account_id)
            data["auth_user"] = {
                "subject": str(profile.account_id),
                "display_name": display_name(profile),
                "auth_mode": "local",
            }
            data["local_auth_version"] = credentials.auth_version
    return {"status": result.value}


@router.post("/identify")
def identify_local(request: Request, payload: IdentifierInput):
    _check_write(request)
    engine = _engine(request)
    if request.app.state.preparation_database_settings.users != "local":
        raise HTTPException(status_code=404, detail="Local accounts are unavailable")
    with Session(engine) as session, session.begin():
        profile = find_local_account(session, payload.identifier)
        if profile is None or not profile.enabled:
            result = {"status": "not_found"}
        else:
            credentials = session.get(
                AccountCredentials, profile.account_id, with_for_update=True
            )
            if credentials is None:
                result = {"status": "not_found"}
            else:
                expire_temporary_password(credentials, datetime.now(UTC))
                if credentials.blocked_at is not None:
                    result = {"status": "blocked"}
                else:
                    result = {
                        "status": "found",
                        "temporary": credentials.temporary_password_hash is not None,
                    }
    return result


@router.post("/logout", status_code=204)
def logout_local(request: Request):
    _check_write(request)
    data = get_session_data(request)
    data.pop("auth_user", None)
    data.pop("local_auth_version", None)


@router.post("/recovery/question")
def recovery_question(request: Request, payload: IdentifierInput):
    _check_write(request)
    engine = _engine(request)
    if request.app.state.preparation_database_settings.users != "local":
        raise HTTPException(status_code=404, detail="Local accounts are unavailable")
    with Session(engine) as session, session.begin():
        profile = find_local_account(session, payload.identifier)
        if profile is None or not profile.enabled:
            return {"status": "not_found"}
        credentials = session.get(
            AccountCredentials, profile.account_id, with_for_update=True
        )
        if credentials is None:
            return {"status": "not_found"}
        now = datetime.now(UTC)
        expire_temporary_password(credentials, now)
        if credentials.blocked_at is not None:
            return {"status": "blocked"}
        if credentials.answer_pause_until and credentials.answer_pause_until > now:
            return {"status": "paused"}
        return {"status": "found", "question_id": credentials.question_id}


@router.post("/recovery/password")
def recover_local_password(request: Request, payload: RecoveryInput):
    _check_write(request)
    engine = _engine(request)
    if request.app.state.preparation_database_settings.users != "local":
        raise HTTPException(status_code=404, detail="Local accounts are unavailable")
    with Session(engine) as session, session.begin():
        profile = find_local_account(session, payload.identifier)
        if profile is None:
            result = AuthenticationResult.DISABLED
        else:
            result = recover_password(
                session,
                profile.account_id,
                payload.answer,
                payload.new_password,
                now=datetime.now(UTC),
            )
    return {"status": result.value}


@router.post("/recovery/request", status_code=204)
def request_local_recovery(request: Request, payload: IdentifierInput):
    _check_write(request)
    engine = _engine(request)
    if request.app.state.preparation_database_settings.users != "local":
        raise HTTPException(status_code=404, detail="Local accounts are unavailable")
    with Session(engine) as session, session.begin():
        profile = find_local_account(session, payload.identifier)
        if profile is not None and profile.enabled:
            request_recovery(session, profile.account_id)


def _moderator(session: Session, request: Request) -> UUID:
    actor = _account(session, request)
    if actor is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    if session.get(AccountRole, (actor, "moderator")) is None:
        raise HTTPException(status_code=403, detail="Moderator role required")
    return actor


@router.get("/moderation/accounts")
def moderation_accounts(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    with Session(_engine(request)) as session, session.begin():
        _moderator(session, request)
        if request.app.state.preparation_database_settings.users != "local":
            raise HTTPException(
                status_code=404, detail="Local accounts are unavailable"
            )
        rows = session.execute(
            select(AccountProfile, AccountCredentials, AccountRecoveryRequest)
            .join(
                AccountCredentials,
                AccountCredentials.account_id == AccountProfile.account_id,
            )
            .outerjoin(
                AccountRecoveryRequest,
                AccountRecoveryRequest.account_id == AccountProfile.account_id,
            )
            .where(
                or_(
                    AccountCredentials.blocked_at.is_not(None),
                    AccountRecoveryRequest.account_id.is_not(None),
                )
            )
            .order_by(AccountProfile.username)
        )
        return [
            {
                "id": str(profile.account_id),
                "username": profile.username,
                "first_name": profile.first_name,
                "last_name": profile.last_name,
                "has_email": bool(profile.email),
                "blocked_at": credentials.blocked_at,
                "blocked_reason": credentials.blocked_reason,
                "requested": recovery is not None,
            }
            for profile, credentials, recovery in rows
        ]


@router.get("/moderation/count")
def moderation_count(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    with Session(_engine(request)) as session, session.begin():
        _moderator(session, request)
        if request.app.state.preparation_database_settings.users != "local":
            raise HTTPException(
                status_code=404, detail="Local accounts are unavailable"
            )
        blocked = session.scalar(
            select(func.count())
            .select_from(AccountCredentials)
            .where(AccountCredentials.blocked_at.is_not(None))
        )
        requests = session.scalar(
            select(func.count()).select_from(AccountRecoveryRequest)
        )
        return {"blocked": blocked, "requests": requests}


@router.get("/moderation/accounts/{account_id}/email")
def moderation_email(request: Request, response: Response, account_id: UUID):
    response.headers["Cache-Control"] = "no-store"
    with Session(_engine(request)) as session, session.begin():
        _moderator(session, request)
        if request.app.state.preparation_database_settings.users != "local":
            raise HTTPException(
                status_code=404, detail="Local accounts are unavailable"
            )
        profile = session.get(AccountProfile, account_id)
        credentials = session.get(AccountCredentials, account_id)
        recovery = session.get(AccountRecoveryRequest, account_id)
        if (
            profile is None
            or credentials is None
            or (credentials.blocked_at is None and recovery is None)
        ):
            raise HTTPException(status_code=404, detail="Recovery not found")
        return {"email": profile.email}


@router.post("/moderation/accounts/{account_id}/resolve")
def moderation_resolve(
    request: Request, response: Response, account_id: UUID, payload: ModerationInput
):
    response.headers["Cache-Control"] = "no-store"
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        moderator = _moderator(session, request)
        if request.app.state.preparation_database_settings.users != "local":
            raise HTTPException(
                status_code=404, detail="Local accounts are unavailable"
            )
        try:
            password = moderate_recovery(
                session,
                account_id,
                moderator,
                temporary=payload.temporary,
                now=datetime.now(UTC),
            )
        except LookupError as exc:
            raise HTTPException(status_code=404, detail="Account not found") from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"temporary_password": password}


@router.get("/games")
def games(request: Request):
    engine = _engine(request)
    settings = request.app.state.preparation_database_settings
    with Session(engine) as session, session.begin():
        actor = _account(session, request)
        if actor is None:
            result = None
        else:
            result = [
                _game_data(game)
                for game in list_games(
                    session, actor, shared_groups=settings.groups == "shared"
                )
            ]
    if result is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return result


@router.post("/games", status_code=201)
def add_game(request: Request, payload: GameCreation):
    if request.headers.get("X-Requested-With") != "XMLHttpRequest":
        raise HTTPException(status_code=403, detail="Missing request confirmation")
    engine = _engine(request)
    with Session(engine) as session, session.begin():
        actor = _account(session, request)
        if actor is None:
            result = None
        else:
            try:
                result = _game_data(create_game(session, actor, payload.title))
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return result


def _stage_data(stage):
    return {
        "id": str(stage.id),
        "plugin_id": stage.plugin_id,
        "position": stage.position,
        "configuration": stage.configuration,
        "verification_state": stage.verification_state,
        "issues": stage.issues,
    }


def _game_for_request(session, request, game_id, *, write=False):
    actor = _account(session, request)
    if actor is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        game = game_for_actor(
            session,
            game_id,
            actor,
            write=write,
            shared_groups=request.app.state.preparation_database_settings.groups
            == "shared",
        )
    except (LookupError, AccessDenied) as exc:
        raise HTTPException(status_code=404, detail="Game not found") from exc
    return actor, game


def _check_write(request):
    if request.headers.get("X-Requested-With") != "XMLHttpRequest":
        raise HTTPException(status_code=403, detail="Missing request confirmation")


@router.get("/games/{game_id}")
def get_game(request: Request, game_id: UUID):
    with Session(_engine(request)) as session, session.begin():
        _, game = _game_for_request(session, request, game_id)
        return {
            **_game_data(game),
            "stages": [_stage_data(stage) for stage in game.stages],
        }


@router.get("/plugins")
def preparation_plugins(request: Request):
    with Session(_engine(request)) as session, session.begin():
        if _account(session, request) is None:
            raise HTTPException(status_code=401, detail="Authentication required")
        registry = request.app.state.preparation_registry
        catalog = {
            item.plugin_id: item for item in session.scalars(select(PluginCatalog))
        }
        return [
            {
                **declaration.to_transport_dict(),
                "validated": catalog[plugin_id].validated,
            }
            for plugin_id, declaration in sorted(registry.declarations.items())
            if plugin_id in catalog and catalog[plugin_id].available
        ]


@router.get("/games/{game_id}/stages/{stage_id}/description")
def stage_description(request: Request, game_id: UUID, stage_id: UUID):
    with Session(_engine(request)) as session, session.begin():
        _, game = _game_for_request(session, request, game_id)
        stage = next((item for item in game.stages if item.id == stage_id), None)
        if stage is None:
            raise HTTPException(status_code=404, detail="Stage not found")
        plugin = request.app.state.preparation_registry.plugins.get(stage.plugin_id)
        if plugin is None:
            raise HTTPException(status_code=503, detail="Plugin unavailable")
        try:
            configuration = StageConfiguration.from_transport_dict(stage.configuration)
            description = plugin.describe_configuration(configuration)
            description.validate_choice_sources({})
            return description.to_transport_dict()
        except Exception as exc:
            raise HTTPException(status_code=503, detail="Plugin unavailable") from exc


@router.post("/games/{game_id}/lock")
def lock_game(request: Request, game_id: UUID):
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        actor, game = _game_for_request(session, request, game_id, write=True)
        try:
            acquire_lock(session, game, actor)
        except Locked as exc:
            raise HTTPException(
                status_code=409, detail={"remaining_seconds": exc.remaining_seconds}
            ) from exc
    return {"locked": True}


@router.delete("/games/{game_id}/lock", status_code=204)
def unlock_game(request: Request, game_id: UUID):
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        actor, game = _game_for_request(session, request, game_id, write=True)
        release_lock(session, game, actor)


@router.post("/games/{game_id}/stages", status_code=201)
def add_stage(request: Request, game_id: UUID, payload: StageInput):
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        actor, game = _game_for_request(session, request, game_id, write=True)
        try:
            require_lock(session, game, actor)
            stage = save_stage(
                session,
                game,
                request.app.state.preparation_registry,
                payload.plugin_id,
                payload.values,
            )
        except AccessDenied as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return _stage_data(stage)


@router.put("/games/{game_id}/stages/{stage_id}")
def update_stage(request: Request, game_id: UUID, stage_id: UUID, payload: StageInput):
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        actor, game = _game_for_request(session, request, game_id, write=True)
        try:
            require_lock(session, game, actor)
            stage = save_stage(
                session,
                game,
                request.app.state.preparation_registry,
                payload.plugin_id,
                payload.values,
                stage_id,
            )
        except AccessDenied as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except LookupError as exc:
            raise HTTPException(status_code=404, detail="Stage not found") from exc
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return _stage_data(stage)


@router.put("/games/{game_id}/stage-order", status_code=204)
def change_stage_order(request: Request, game_id: UUID, payload: StageOrder):
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        actor, game = _game_for_request(session, request, game_id, write=True)
        try:
            require_lock(session, game, actor)
            reorder_stages(session, game, payload.stage_ids)
        except AccessDenied as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.delete("/games/{game_id}/stages/{stage_id}", status_code=204)
def delete_stage(request: Request, game_id: UUID, stage_id: UUID):
    _check_write(request)
    with Session(_engine(request)) as session, session.begin():
        actor, game = _game_for_request(session, request, game_id, write=True)
        try:
            require_lock(session, game, actor)
            remove_stage(session, game, stage_id)
        except AccessDenied as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except LookupError as exc:
            raise HTTPException(status_code=404, detail="Stage not found") from exc
