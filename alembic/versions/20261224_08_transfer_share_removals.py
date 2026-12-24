"""Keep the share removals confirmed in a pending transfer."""

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision = "20261224_08"
down_revision = "20261224_07"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.add_column(
        "game_transfer_request",
        sa.Column(
            "shares_to_remove",
            JSONB,
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        schema=schema,
    )


def downgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.drop_column("game_transfer_request", "shares_to_remove", schema=schema)
