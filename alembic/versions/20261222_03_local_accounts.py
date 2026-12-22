"""Add local account credentials and recovery state."""

import sqlalchemy as sa

from alembic import op

revision = "20261222_03"
down_revision = "20261222_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    if settings.users != "local":
        return
    schema = settings.schema
    op.create_index(
        "uq_account_profile_username_ci",
        "account_profile",
        [sa.text("lower(username)")],
        unique=True,
        schema=schema,
    )
    op.create_index(
        "uq_account_profile_email_ci",
        "account_profile",
        [sa.text("lower(email)")],
        unique=True,
        schema=schema,
    )
    op.add_column(
        "account_profile",
        sa.Column(
            "display_format", sa.String(), nullable=False, server_default="username"
        ),
        schema=schema,
    )
    op.create_check_constraint(
        "ck_account_profile_display_format",
        "account_profile",
        "display_format IN ('username', 'first_name', 'first_last', 'last_first')",
        schema=schema,
    )
    op.create_table(
        "account_credentials",
        sa.Column("account_id", sa.Uuid(), primary_key=True),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("answer_hash", sa.Text(), nullable=False),
        sa.Column(
            "password_failures", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column("answer_failures", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("password_pause_until", sa.DateTime(timezone=True)),
        sa.Column("answer_pause_until", sa.DateTime(timezone=True)),
        sa.Column("blocked_at", sa.DateTime(timezone=True)),
        sa.Column("blocked_reason", sa.String()),
        sa.Column("temporary_password_hash", sa.Text()),
        sa.Column("temporary_password_expires_at", sa.DateTime(timezone=True)),
        sa.Column("temporary_blocked_reason", sa.String()),
        sa.Column(
            "temporary_was_blocked",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.ForeignKeyConstraint(
            ["account_id"], [f"{schema}.account.id"], ondelete="CASCADE"
        ),
        sa.CheckConstraint(
            "question_id BETWEEN 1 AND 5", name="ck_credentials_question"
        ),
        sa.CheckConstraint(
            "password_failures >= 0 AND answer_failures >= 0",
            name="ck_credentials_failures",
        ),
        sa.CheckConstraint(
            "(blocked_at IS NULL AND blocked_reason IS NULL) OR "
            "(blocked_at IS NOT NULL AND blocked_reason IS NOT NULL "
            "AND blocked_reason IN ('password', 'answer'))",
            name="ck_credentials_block",
        ),
        sa.CheckConstraint(
            "(temporary_password_hash IS NULL) = "
            "(temporary_password_expires_at IS NULL)",
            name="ck_credentials_temporary",
        ),
        schema=schema,
    )
    op.create_table(
        "account_recovery_request",
        sa.Column("account_id", sa.Uuid(), primary_key=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["account_id"], [f"{schema}.account.id"], ondelete="CASCADE"
        ),
        schema=schema,
    )
    op.create_table(
        "account_moderation_event",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("account_id", sa.Uuid(), nullable=True),
        sa.Column("moderator_id", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("temporary_password", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["account_id"], [f"{schema}.account.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["moderator_id"], [f"{schema}.account.id"], ondelete="SET NULL"
        ),
        schema=schema,
    )


def downgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    if settings.users != "local":
        return
    schema = settings.schema
    op.drop_table("account_moderation_event", schema=schema)
    op.drop_table("account_recovery_request", schema=schema)
    op.drop_table("account_credentials", schema=schema)
    op.drop_constraint(
        "ck_account_profile_display_format", "account_profile", schema=schema
    )
    op.drop_column("account_profile", "display_format", schema=schema)
    op.drop_index(
        "uq_account_profile_email_ci", table_name="account_profile", schema=schema
    )
    op.drop_index(
        "uq_account_profile_username_ci", table_name="account_profile", schema=schema
    )
