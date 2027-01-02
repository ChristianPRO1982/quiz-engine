"""Invalidate local sessions after security-sensitive account changes."""

import sqlalchemy as sa

from alembic import op

revision = "20261222_04"
down_revision = "20261222_03"
branch_labels = None
depends_on = None


def upgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    if settings.users == "local":
        op.add_column(
            "account_credentials",
            sa.Column("auth_version", sa.Integer(), nullable=False, server_default="0"),
            schema=settings.schema,
        )


def downgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    if settings.users == "local":
        op.drop_column("account_credentials", "auth_version", schema=settings.schema)
