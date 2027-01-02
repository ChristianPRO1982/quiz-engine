"""Store revocable local browser connections."""

import sqlalchemy as sa

from alembic import op

revision = "20261223_05"
down_revision = "20261222_04"
branch_labels = None
depends_on = None


def upgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    if settings.users != "local":
        return
    op.create_table(
        "local_access",
        sa.Column("token_digest", sa.String(64), primary_key=True),
        sa.Column(
            "account_id",
            sa.Uuid(),
            sa.ForeignKey(f"{settings.schema}.account.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("auth_version", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        schema=settings.schema,
    )
    op.create_index(
        "ix_local_access_account_id",
        "local_access",
        ["account_id"],
        schema=settings.schema,
    )


def downgrade() -> None:
    settings = op.get_context().opts["database_settings"]
    if settings.users == "local":
        op.drop_table("local_access", schema=settings.schema)
