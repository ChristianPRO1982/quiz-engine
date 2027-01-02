"""Persist editorial validation and individual sharing permissions."""

import sqlalchemy as sa

from alembic import op

revision = "20261224_07"
down_revision = "20261223_06"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.add_column(
        "game",
        sa.Column(
            "editorially_validated",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
        schema=schema,
    )
    op.add_column(
        "game_contributor",
        sa.Column(
            "permission", sa.String(), server_default="contribute", nullable=False
        ),
        schema=schema,
    )
    op.create_check_constraint(
        op.f("ck_game_contributor_permission"),
        "game_contributor",
        "permission IN ('read', 'contribute')",
        schema=schema,
    )
    group_schema = op.get_context().opts["database_settings"].group_schema
    op.create_table(
        "game_transfer_request",
        sa.Column("game_id", sa.Uuid(), primary_key=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("target_account_id", sa.Uuid()),
        sa.Column("target_group_id", sa.Integer()),
        sa.ForeignKeyConstraint(["game_id"], [f"{schema}.game.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["target_account_id"], [f"{schema}.account.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["target_group_id"],
            [f"{group_schema}.g_groups.group_id"],
            ondelete="CASCADE",
        ),
        sa.CheckConstraint(
            "(target_account_id IS NULL) <> (target_group_id IS NULL)",
            name=op.f("ck_game_transfer_request_exactly_one_recipient"),
        ),
        schema=schema,
    )
    for column in ("target_account_id", "target_group_id"):
        op.create_index(
            op.f(f"ix_game_transfer_request_{column}"),
            "game_transfer_request",
            [column],
            schema=schema,
        )


def downgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.drop_table("game_transfer_request", schema=schema)
    op.execute(
        sa.delete(
            sa.table("game_contributor", sa.column("permission"), schema=schema)
        ).where(sa.column("permission") == "read")
    )
    op.drop_constraint(
        op.f("ck_game_contributor_permission"), "game_contributor", schema=schema
    )
    op.drop_column("game_contributor", "permission", schema=schema)
    op.drop_column("game", "editorially_validated", schema=schema)
