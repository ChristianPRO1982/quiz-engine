"""Track whether a pending plugin compatibility check blocks a game."""

import sqlalchemy as sa

from alembic import op

revision = "20261231_10"
down_revision = "20261231_09"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.add_column(
        "game_stage",
        sa.Column(
            "compatibility_blocking",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
        schema=schema,
    )
    stage = sa.table(
        "game_stage",
        sa.column("verification_state", sa.String()),
        sa.column("compatibility_blocking", sa.Boolean()),
        schema=schema,
    )
    op.execute(
        stage.update()
        .where(stage.c.verification_state == "valid")
        .values(compatibility_blocking=False)
    )


def downgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.drop_column("game_stage", "compatibility_blocking", schema=schema)
