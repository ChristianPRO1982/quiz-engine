"""Create the game preparation schema."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "20261222_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    schema = settings.schema
    group_schema = settings.group_schema
    if settings.groups == "local":
        op.create_table(
            "g_groups",
            sa.Column(
                "group_id", sa.Integer(), sa.Identity(always=False), nullable=False
            ),
            sa.Column("name", sa.String(), nullable=False),
            sa.Column("info", sa.Text(), nullable=True),
            sa.Column("secret_ciphertext", sa.Text(), nullable=True),
            sa.Column("status", sa.String(), server_default="open", nullable=False),
            sa.CheckConstraint(
                "status IN ('open', 'private')", name=op.f("ck_g_groups_status")
            ),
            sa.PrimaryKeyConstraint("group_id", name=op.f("pk_g_groups")),
            schema=group_schema,
        )
        op.create_index(
            op.f("ix_g_groups_status"),
            "g_groups",
            ["status"],
            unique=False,
            schema=group_schema,
        )
        op.create_index(
            "uq_g_groups_name_ci",
            "g_groups",
            [sa.literal_column("lower(name)")],
            unique=True,
            schema=group_schema,
        )
    op.create_table(
        "account",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("shared_user_id", sa.Uuid(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_account")),
        sa.UniqueConstraint("shared_user_id", name=op.f("uq_account_shared_user_id")),
        schema=schema,
    )
    op.create_table(
        "plugin_catalog",
        sa.Column("plugin_id", sa.String(), nullable=False),
        sa.Column("version", sa.String(), nullable=False),
        sa.Column("family", sa.String(), nullable=False),
        sa.Column(
            "available", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.PrimaryKeyConstraint("plugin_id", name=op.f("pk_plugin_catalog")),
        schema=schema,
    )
    op.create_table(
        "account_identity",
        sa.Column("provider", sa.String(), nullable=False),
        sa.Column("subject", sa.String(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["account_id"],
            [f"{schema}.account.id"],
            name=op.f("fk_account_identity_account_id_account"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "provider", "subject", name=op.f("pk_account_identity")
        ),
        schema=schema,
    )
    op.create_index(
        op.f("ix_account_identity_account_id"),
        "account_identity",
        ["account_id"],
        unique=False,
        schema=schema,
    )
    if settings.users == "local":
        op.create_table(
            "account_profile",
            sa.Column("account_id", sa.Uuid(), nullable=False),
            sa.Column("username", sa.String(), nullable=True),
            sa.Column("first_name", sa.String(), nullable=True),
            sa.Column("last_name", sa.String(), nullable=True),
            sa.Column("email", sa.String(), nullable=True),
            sa.Column(
                "enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False
            ),
            sa.Column(
                "email_verified",
                sa.Boolean(),
                server_default=sa.text("false"),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["account_id"],
                [f"{schema}.account.id"],
                name=op.f("fk_account_profile_account_id_account"),
                ondelete="CASCADE",
            ),
            sa.PrimaryKeyConstraint("account_id", name=op.f("pk_account_profile")),
            schema=schema,
        )
    op.create_table(
        "account_role",
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["account_id"],
            [f"{schema}.account.id"],
            name=op.f("fk_account_role_account_id_account"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("account_id", "role", name=op.f("pk_account_role")),
        schema=schema,
    )
    if settings.groups == "local":
        op.create_table(
            "g_group_user",
            sa.Column("group_id", sa.Integer(), nullable=False),
            sa.Column("member_id", sa.Uuid(), nullable=False),
            sa.Column(
                "is_group_admin",
                sa.Boolean(),
                server_default=sa.text("false"),
                nullable=False,
            ),
            sa.ForeignKeyConstraint(
                ["group_id"],
                [f"{group_schema}.g_groups.group_id"],
                name=op.f("fk_g_group_user_group_id_g_groups"),
                ondelete="CASCADE",
            ),
            sa.ForeignKeyConstraint(
                ["member_id"],
                [f"{schema}.account.id"],
                name=op.f("fk_g_group_user_member_id_account"),
                ondelete="CASCADE",
            ),
            sa.PrimaryKeyConstraint(
                "group_id", "member_id", name=op.f("pk_g_group_user")
            ),
            schema=schema,
        )
        op.create_index(
            op.f("ix_g_group_user_is_group_admin"),
            "g_group_user",
            ["is_group_admin"],
            unique=False,
            schema=schema,
        )
    if settings.groups == "local":
        op.create_table(
            "g_group_user_ask_to_join",
            sa.Column("group_id", sa.Integer(), nullable=False),
            sa.Column("member_id", sa.Uuid(), nullable=False),
            sa.ForeignKeyConstraint(
                ["group_id"],
                [f"{group_schema}.g_groups.group_id"],
                name=op.f("fk_g_group_user_ask_to_join_group_id_g_groups"),
                ondelete="CASCADE",
            ),
            sa.ForeignKeyConstraint(
                ["member_id"],
                [f"{schema}.account.id"],
                name=op.f("fk_g_group_user_ask_to_join_member_id_account"),
                ondelete="CASCADE",
            ),
            sa.PrimaryKeyConstraint(
                "group_id", "member_id", name=op.f("pk_g_group_user_ask_to_join")
            ),
            schema=schema,
        )
    op.create_table(
        "game",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "session_label", sa.String(), server_default="partie", nullable=False
        ),
        sa.Column(
            "score_mode", sa.String(), server_default="score_default", nullable=False
        ),
        sa.Column(
            "score_visibility", sa.String(), server_default="hidden", nullable=False
        ),
        sa.Column(
            "allow_result_retention",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "allow_result_email",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "score_mode IN ('score_default', 'grade_default', 'grade_only')",
            name=op.f("ck_game_score_mode"),
        ),
        sa.CheckConstraint(
            "score_visibility IN "
            "('live_and_final', 'final_only', 'hidden', 'forbidden')",
            name=op.f("ck_game_score_visibility"),
        ),
        sa.CheckConstraint(
            "NOT allow_result_email OR allow_result_retention",
            name=op.f("ck_game_email_retention"),
        ),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            [f"{schema}.account.id"],
            name=op.f("fk_game_owner_id_account"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_game")),
        schema=schema,
    )
    op.create_index(
        op.f("ix_game_owner_id"), "game", ["owner_id"], unique=False, schema=schema
    )
    op.create_table(
        "game_contributor",
        sa.Column("game_id", sa.Uuid(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["account_id"],
            [f"{schema}.account.id"],
            name=op.f("fk_game_contributor_account_id_account"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["game_id"],
            [f"{schema}.game.id"],
            name=op.f("fk_game_contributor_game_id_game"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "game_id", "account_id", name=op.f("pk_game_contributor")
        ),
        schema=schema,
    )
    op.create_index(
        op.f("ix_game_contributor_account_id"),
        "game_contributor",
        ["account_id"],
        unique=False,
        schema=schema,
    )
    op.create_table(
        "game_edit_lock",
        sa.Column("game_id", sa.Uuid(), nullable=False),
        sa.Column("holder_id", sa.Uuid(), nullable=False),
        sa.Column(
            "last_activity_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["game_id"],
            [f"{schema}.game.id"],
            name=op.f("fk_game_edit_lock_game_id_game"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["holder_id"],
            [f"{schema}.account.id"],
            name=op.f("fk_game_edit_lock_holder_id_account"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("game_id", name=op.f("pk_game_edit_lock")),
        schema=schema,
    )
    op.create_index(
        op.f("ix_game_edit_lock_holder_id"),
        "game_edit_lock",
        ["holder_id"],
        unique=False,
        schema=schema,
    )
    op.create_table(
        "game_group_grant",
        sa.Column("game_id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("permission", sa.String(), nullable=False),
        sa.CheckConstraint(
            "permission IN ('read', 'contribute')",
            name=op.f("ck_game_group_grant_permission"),
        ),
        sa.ForeignKeyConstraint(
            ["game_id"],
            [f"{schema}.game.id"],
            name=op.f("fk_game_group_grant_game_id_game"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["group_id"],
            [f"{group_schema}.g_groups.group_id"],
            name=op.f("fk_game_group_grant_group_id_g_groups"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "game_id", "group_id", name=op.f("pk_game_group_grant")
        ),
        schema=schema,
    )
    op.create_index(
        op.f("ix_game_group_grant_group_id"),
        "game_group_grant",
        ["group_id"],
        unique=False,
        schema=schema,
    )
    op.create_table(
        "game_stage",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("game_id", sa.Uuid(), nullable=False),
        sa.Column("plugin_id", sa.String(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("configuration", postgresql.JSONB(), nullable=False),
        sa.Column("configuration_plugin_version", sa.String(), nullable=False),
        sa.Column("verified_plugin_version", sa.String(), nullable=True),
        sa.Column(
            "verification_state", sa.String(), server_default="pending", nullable=False
        ),
        sa.Column("issues", postgresql.JSONB(), server_default="[]", nullable=False),
        sa.CheckConstraint(
            "jsonb_typeof(configuration) = 'object'",
            name=op.f("ck_game_stage_config_object"),
        ),
        sa.CheckConstraint(
            "jsonb_typeof(issues) = 'array'", name=op.f("ck_game_stage_issues_array")
        ),
        sa.CheckConstraint(
            "verification_state <> 'valid' OR verified_plugin_version IS NOT NULL",
            name=op.f("ck_game_stage_verified_version"),
        ),
        sa.CheckConstraint(
            "verification_state IN ('pending', 'valid', 'invalid')",
            name=op.f("ck_game_stage_verification_state"),
        ),
        sa.CheckConstraint("position >= 0", name=op.f("ck_game_stage_position")),
        sa.ForeignKeyConstraint(
            ["game_id"],
            [f"{schema}.game.id"],
            name=op.f("fk_game_stage_game_id_game"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["plugin_id"],
            [f"{schema}.plugin_catalog.plugin_id"],
            name=op.f("fk_game_stage_plugin_id_plugin_catalog"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_game_stage")),
        sa.UniqueConstraint(
            "game_id",
            "position",
            deferrable=True,
            initially="DEFERRED",
            name=op.f("uq_game_stage_game_id"),
        ),
        schema=schema,
    )
    op.create_index(
        op.f("ix_game_stage_plugin_id"),
        "game_stage",
        ["plugin_id"],
        unique=False,
        schema=schema,
    )
    if settings.users == "shared":
        op.alter_column("account", "shared_user_id", nullable=False, schema=schema)
        op.create_foreign_key(
            "fk_account_shared_user_id_users",
            "account",
            "users",
            ["shared_user_id"],
            ["id"],
            source_schema=schema,
            referent_schema="users",
            ondelete="CASCADE",
        )
    else:
        op.create_check_constraint(
            "ck_account_local_only", "account", "shared_user_id IS NULL", schema=schema
        )
    if settings.groups == "local":
        quoted_schema = op.get_context().dialect.identifier_preparer.quote_schema(
            schema
        )
        op.execute(f"""
            CREATE FUNCTION {quoted_schema}.delete_group_join_request() RETURNS trigger
            LANGUAGE plpgsql AS $$
            BEGIN
                DELETE FROM {quoted_schema}.g_group_user_ask_to_join
                WHERE group_id = OLD.group_id AND member_id = OLD.member_id;
                RETURN OLD;
            END;
            $$
        """)
        op.execute(f"""
            CREATE TRIGGER delete_group_join_request AFTER DELETE
            ON {quoted_schema}.g_group_user FOR EACH ROW
            EXECUTE FUNCTION {quoted_schema}.delete_group_join_request()
        """)
    mode = op.create_table(
        "storage_mode",
        sa.Column(
            "singleton", sa.Boolean(), primary_key=True, server_default=sa.true()
        ),
        sa.Column("users", sa.String(), nullable=False),
        sa.Column("groups", sa.String(), nullable=False),
        sa.CheckConstraint("singleton", name="ck_storage_mode_singleton"),
        schema=schema,
    )
    op.bulk_insert(mode, [{"users": settings.users, "groups": settings.groups}])


def downgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    schema = settings.schema
    for table in (
        "storage_mode",
        "game_stage",
        "game_group_grant",
        "game_edit_lock",
        "game_contributor",
        "game",
        "plugin_catalog",
        "account_role",
        "account_identity",
    ):
        op.drop_table(table, schema=schema)
    if settings.groups == "local":
        op.drop_table("g_group_user", schema=schema)
        op.drop_table("g_group_user_ask_to_join", schema=schema)
        op.drop_table("g_groups", schema=schema)
        quoted_schema = op.get_context().dialect.identifier_preparer.quote_schema(
            schema
        )
        op.execute(f"DROP FUNCTION {quoted_schema}.delete_group_join_request()")
    if settings.users == "local":
        op.drop_table("account_profile", schema=schema)
    op.drop_table("account", schema=schema)
