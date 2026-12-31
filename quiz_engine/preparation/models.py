"""Persistent data for preparing games, separate from the historical engine."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from quiz_engine.preparation.database import APP_SCHEMA, GROUP_SCHEMA

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class PreparationBase(DeclarativeBase):
    metadata = sa.MetaData(schema=APP_SCHEMA, naming_convention=NAMING_CONVENTION)


def app_fk(target: str) -> sa.ForeignKey:
    return sa.ForeignKey(f"{APP_SCHEMA}.{target}", ondelete="CASCADE")


class Account(PreparationBase):
    __tablename__ = "account"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    shared_user_id: Mapped[UUID | None] = mapped_column(unique=True)


class AccountIdentity(PreparationBase):
    __tablename__ = "account_identity"

    provider: Mapped[str] = mapped_column(primary_key=True)
    subject: Mapped[str] = mapped_column(primary_key=True)
    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), index=True)


class AccountProfile(PreparationBase):
    __tablename__ = "account_profile"

    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)
    username: Mapped[str | None]
    first_name: Mapped[str | None]
    last_name: Mapped[str | None]
    email: Mapped[str | None]
    display_format: Mapped[str] = mapped_column(server_default="username")
    enabled: Mapped[bool] = mapped_column(server_default=sa.true())
    email_verified: Mapped[bool] = mapped_column(server_default=sa.false())


class AccountRole(PreparationBase):
    __tablename__ = "account_role"

    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)
    role: Mapped[str] = mapped_column(primary_key=True)


class AccountCredentials(PreparationBase):
    __tablename__ = "account_credentials"

    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)
    auth_version: Mapped[int] = mapped_column(server_default="0")
    password_hash: Mapped[str] = mapped_column(sa.Text)
    question_id: Mapped[int]
    answer_hash: Mapped[str] = mapped_column(sa.Text)
    password_failures: Mapped[int] = mapped_column(server_default="0")
    answer_failures: Mapped[int] = mapped_column(server_default="0")
    password_pause_until: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True)
    )
    answer_pause_until: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True)
    )
    blocked_at: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True))
    blocked_reason: Mapped[str | None]
    temporary_password_hash: Mapped[str | None] = mapped_column(sa.Text)
    temporary_password_expires_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True)
    )
    temporary_blocked_reason: Mapped[str | None]
    temporary_was_blocked: Mapped[bool] = mapped_column(server_default=sa.false())


class AccountRecoveryRequest(PreparationBase):
    __tablename__ = "account_recovery_request"

    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )


class AccountModerationEvent(PreparationBase):
    __tablename__ = "account_moderation_event"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    account_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey(f"{APP_SCHEMA}.account.id", ondelete="SET NULL")
    )
    moderator_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey(f"{APP_SCHEMA}.account.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    temporary_password: Mapped[bool]


class Group(PreparationBase):
    __tablename__ = "g_groups"
    __table_args__ = (
        sa.CheckConstraint("status IN ('open', 'private')", name="status"),
        {"schema": GROUP_SCHEMA},
    )

    group_id: Mapped[int] = mapped_column(sa.Identity(), primary_key=True)
    name: Mapped[str]
    info: Mapped[str | None] = mapped_column(sa.Text)
    secret_ciphertext: Mapped[str | None] = mapped_column(sa.Text)
    status: Mapped[str] = mapped_column(server_default="open", index=True)


sa.Index("uq_g_groups_name_ci", sa.func.lower(Group.name), unique=True)


class GroupMembership(PreparationBase):
    __tablename__ = "g_group_user"

    group_id: Mapped[int] = mapped_column(
        sa.ForeignKey(f"{GROUP_SCHEMA}.g_groups.group_id", ondelete="CASCADE"),
        primary_key=True,
    )
    member_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)
    is_group_admin: Mapped[bool] = mapped_column(server_default=sa.false(), index=True)


class GroupJoinRequest(PreparationBase):
    __tablename__ = "g_group_user_ask_to_join"

    group_id: Mapped[int] = mapped_column(
        sa.ForeignKey(f"{GROUP_SCHEMA}.g_groups.group_id", ondelete="CASCADE"),
        primary_key=True,
    )
    member_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)


class PluginCatalog(PreparationBase):
    __tablename__ = "plugin_catalog"

    plugin_id: Mapped[str] = mapped_column(primary_key=True)
    version: Mapped[str]
    family: Mapped[str]
    available: Mapped[bool] = mapped_column(server_default=sa.true())
    validated: Mapped[bool] = mapped_column(server_default=sa.false())


class PluginInstallation(PreparationBase):
    __tablename__ = "plugin_installation"

    plugin_id: Mapped[str] = mapped_column(
        sa.ForeignKey(f"{APP_SCHEMA}.plugin_catalog.plugin_id"), primary_key=True
    )
    version: Mapped[str]
    family: Mapped[str]


class Game(PreparationBase):
    __tablename__ = "game"
    __table_args__ = (
        sa.CheckConstraint(
            "(owner_id IS NULL) <> (owner_group_id IS NULL)", name="exactly_one_owner"
        ),
        sa.CheckConstraint("like_count >= 0", name="like_count_nonnegative"),
        sa.CheckConstraint(
            "score_mode IN ('score_default', 'grade_default', 'grade_only')",
            name="score_mode",
        ),
        sa.CheckConstraint(
            "score_visibility IN "
            "('live_and_final', 'final_only', 'hidden', 'forbidden')",
            name="score_visibility",
        ),
        sa.CheckConstraint(
            "NOT allow_result_email OR allow_result_retention", name="email_retention"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    owner_id: Mapped[UUID | None] = mapped_column(app_fk("account.id"), index=True)
    owner_group_id: Mapped[int | None] = mapped_column(
        sa.ForeignKey(f"{GROUP_SCHEMA}.g_groups.group_id", ondelete="CASCADE"),
        index=True,
    )
    is_public: Mapped[bool] = mapped_column(server_default=sa.false())
    editorially_validated: Mapped[bool] = mapped_column(server_default=sa.false())
    like_count: Mapped[int] = mapped_column(server_default="0")
    title: Mapped[str]
    description: Mapped[str | None] = mapped_column(sa.Text)
    session_label: Mapped[str] = mapped_column(server_default="partie")
    score_mode: Mapped[str] = mapped_column(server_default="score_default")
    score_visibility: Mapped[str] = mapped_column(server_default="hidden")
    allow_result_retention: Mapped[bool] = mapped_column(server_default=sa.false())
    allow_result_email: Mapped[bool] = mapped_column(server_default=sa.false())
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()
    )
    stages: Mapped[list["GameStage"]] = relationship(
        order_by="GameStage.position",
        cascade="all, delete-orphan",
        passive_deletes=True,
        back_populates="game",
    )


class GameFavorite(PreparationBase):
    __tablename__ = "game_favorite"

    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), primary_key=True)
    game_id: Mapped[UUID] = mapped_column(
        app_fk("game.id"), primary_key=True, index=True
    )


class GameTransferRequest(PreparationBase):
    __tablename__ = "game_transfer_request"
    __table_args__ = (
        sa.CheckConstraint(
            "(target_account_id IS NULL) <> (target_group_id IS NULL)",
            name="exactly_one_recipient",
        ),
    )

    game_id: Mapped[UUID] = mapped_column(app_fk("game.id"), primary_key=True)
    id: Mapped[UUID] = mapped_column(default=uuid4)
    target_account_id: Mapped[UUID | None] = mapped_column(
        app_fk("account.id"), index=True
    )
    target_group_id: Mapped[int | None] = mapped_column(
        sa.ForeignKey(f"{GROUP_SCHEMA}.g_groups.group_id", ondelete="CASCADE"),
        index=True,
    )
    shares_to_remove: Mapped[list[dict]] = mapped_column(
        JSONB, server_default=sa.text("'[]'::jsonb")
    )


class GameStage(PreparationBase):
    __tablename__ = "game_stage"
    __table_args__ = (
        sa.UniqueConstraint(
            "game_id", "position", deferrable=True, initially="DEFERRED"
        ),
        sa.CheckConstraint("position >= 0", name="position"),
        sa.CheckConstraint(
            "verification_state IN ('pending', 'valid', 'invalid')",
            name="verification_state",
        ),
        sa.CheckConstraint(
            "verification_state <> 'valid' OR verified_plugin_version IS NOT NULL",
            name="verified_version",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(configuration) = 'object'", name="config_object"
        ),
        sa.CheckConstraint("jsonb_typeof(issues) = 'array'", name="issues_array"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    game_id: Mapped[UUID] = mapped_column(app_fk("game.id"))
    plugin_id: Mapped[str] = mapped_column(
        sa.ForeignKey(f"{APP_SCHEMA}.plugin_catalog.plugin_id"), index=True
    )
    position: Mapped[int]
    configuration: Mapped[dict[str, Any]] = mapped_column(JSONB)
    configuration_plugin_version: Mapped[str]
    verified_plugin_version: Mapped[str | None]
    verification_state: Mapped[str] = mapped_column(server_default="pending")
    compatibility_blocking: Mapped[bool] = mapped_column(server_default=sa.true())
    issues: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default="[]")
    game: Mapped[Game] = relationship(back_populates="stages")


class GameContributor(PreparationBase):
    __tablename__ = "game_contributor"
    __table_args__ = (
        sa.CheckConstraint("permission IN ('read', 'contribute')", name="permission"),
    )

    game_id: Mapped[UUID] = mapped_column(app_fk("game.id"), primary_key=True)
    account_id: Mapped[UUID] = mapped_column(
        app_fk("account.id"), primary_key=True, index=True
    )
    permission: Mapped[str] = mapped_column(server_default="contribute")


class GameGroupGrant(PreparationBase):
    __tablename__ = "game_group_grant"
    __table_args__ = (
        sa.CheckConstraint("permission IN ('read', 'contribute')", name="permission"),
    )

    game_id: Mapped[UUID] = mapped_column(app_fk("game.id"), primary_key=True)
    group_id: Mapped[int] = mapped_column(
        sa.ForeignKey(f"{GROUP_SCHEMA}.g_groups.group_id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
    permission: Mapped[str]


class GameEditLock(PreparationBase):
    __tablename__ = "game_edit_lock"

    game_id: Mapped[UUID] = mapped_column(app_fk("game.id"), primary_key=True)
    holder_id: Mapped[UUID] = mapped_column(app_fk("account.id"), index=True)
    last_activity_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )


class LocalAccess(PreparationBase):
    __tablename__ = "local_access"

    token_digest: Mapped[str] = mapped_column(sa.String(64), primary_key=True)
    account_id: Mapped[UUID] = mapped_column(app_fk("account.id"), index=True)
    auth_version: Mapped[int]
    expires_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True))
