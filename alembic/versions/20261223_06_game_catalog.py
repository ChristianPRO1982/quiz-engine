"""Add ownership, visibility, favorites, and likes for the game catalog."""

import sqlalchemy as sa

from alembic import op

revision = "20261223_06"
down_revision = "20261223_05"
branch_labels = None
depends_on = None


def upgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    schema = settings.schema
    op.add_column("game", sa.Column("owner_group_id", sa.Integer()), schema=schema)
    op.create_foreign_key(
        op.f("fk_game_owner_group_id_g_groups"),
        "game",
        "g_groups",
        ["owner_group_id"],
        ["group_id"],
        source_schema=schema,
        referent_schema=settings.group_schema,
        ondelete="CASCADE",
    )
    op.create_index(
        op.f("ix_game_owner_group_id"), "game", ["owner_group_id"], schema=schema
    )
    op.alter_column("game", "owner_id", nullable=True, schema=schema)
    op.create_check_constraint(
        op.f("ck_game_exactly_one_owner"),
        "game",
        "(owner_id IS NULL) <> (owner_group_id IS NULL)",
        schema=schema,
    )
    # Existing games were accessible only through ownership and grants.
    op.add_column(
        "game",
        sa.Column("is_public", sa.Boolean(), nullable=False, server_default=sa.false()),
        schema=schema,
    )
    op.add_column(
        "game",
        sa.Column("like_count", sa.Integer(), nullable=False, server_default="0"),
        schema=schema,
    )
    op.create_check_constraint(
        op.f("ck_game_like_count_nonnegative"), "game", "like_count >= 0", schema=schema
    )
    op.create_table(
        "game_favorite",
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("game_id", sa.Uuid(), nullable=False),
        sa.PrimaryKeyConstraint("account_id", "game_id", name=op.f("pk_game_favorite")),
        sa.ForeignKeyConstraint(
            ["account_id"],
            [f"{schema}.account.id"],
            name=op.f("fk_game_favorite_account_id_account"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["game_id"],
            [f"{schema}.game.id"],
            name=op.f("fk_game_favorite_game_id_game"),
            ondelete="CASCADE",
        ),
        schema=schema,
    )
    op.create_index(
        op.f("ix_game_favorite_game_id"), "game_favorite", ["game_id"], schema=schema
    )


def downgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    schema = settings.schema
    # Fail before removing features if a game still belongs to a group.
    op.alter_column("game", "owner_id", nullable=False, schema=schema)
    op.drop_table("game_favorite", schema=schema)
    op.drop_constraint(
        op.f("ck_game_like_count_nonnegative"), "game", type_="check", schema=schema
    )
    op.drop_column("game", "like_count", schema=schema)
    op.drop_column("game", "is_public", schema=schema)
    op.drop_constraint(
        op.f("ck_game_exactly_one_owner"), "game", type_="check", schema=schema
    )
    op.drop_column("game", "owner_group_id", schema=schema)
