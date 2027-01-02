"""Add the technical registry alongside persistent plugin references."""

import sqlalchemy as sa

from alembic import op

revision = "20261231_09"
down_revision = "20261224_08"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.create_table(
        "plugin_installation",
        sa.Column("plugin_id", sa.String(), nullable=False),
        sa.Column("version", sa.String(), nullable=False),
        sa.Column("family", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["plugin_id"],
            [f"{schema}.plugin_catalog.plugin_id"],
            name="fk_plugin_installation_plugin_id_plugin_catalog",
        ),
        sa.PrimaryKeyConstraint("plugin_id", name="pk_plugin_installation"),
        schema=schema,
    )
    registry = sa.table(
        "plugin_installation",
        sa.column("plugin_id"),
        sa.column("version"),
        sa.column("family"),
        schema=schema,
    )
    references = sa.table(
        "plugin_catalog",
        sa.column("plugin_id"),
        sa.column("version"),
        sa.column("family"),
        sa.column("available", sa.Boolean()),
        schema=schema,
    )
    op.execute(
        registry.insert().from_select(
            ["plugin_id", "version", "family"],
            sa.select(
                references.c.plugin_id, references.c.version, references.c.family
            ).where(references.c.available.is_(True)),
        )
    )


def downgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.drop_table("plugin_installation", schema=schema)
