"""Track moderator validation independently of plugin availability."""

import sqlalchemy as sa

from alembic import op

revision = "20261222_02"
down_revision = "20261222_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.add_column(
        "plugin_catalog",
        sa.Column("validated", sa.Boolean(), nullable=False, server_default=sa.false()),
        schema=schema,
    )


def downgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.drop_column("plugin_catalog", "validated", schema=schema)
