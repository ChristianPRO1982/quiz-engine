"""Run migrations for the preparation schema."""

import sqlalchemy as sa

from alembic import context
from quiz_engine.preparation.database import (
    DatabaseSettings,
    database_url_from_environment,
    preparation_engine,
)

settings = DatabaseSettings.load(
    context.get_x_argument(as_dictionary=True).get("config", "config.ini")
)
options = {
    "version_table_schema": settings.schema,
    "database_settings": settings,
}


def run_offline() -> None:
    context.configure(dialect_name="postgresql", literal_binds=True, **options)
    with context.begin_transaction():
        context.run_migrations()


def run_online() -> None:
    url = context.config.attributes.get("database_url")
    engine = preparation_engine(url or database_url_from_environment(), settings)
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql("SET LOCAL search_path TO pg_catalog")
            connection.execute(
                sa.text("SELECT pg_advisory_xact_lock(hashtext(:schema))"),
                {"schema": settings.schema},
            )
            if not sa.inspect(connection).has_schema(settings.schema):
                raise RuntimeError(
                    f"PostgreSQL schema {settings.schema!r} must be provisioned "
                    "before running migrations."
                )
            if sa.inspect(connection).has_table("storage_mode", schema=settings.schema):
                mode = sa.table(
                    "storage_mode",
                    sa.column("users"),
                    sa.column("groups"),
                    schema=settings.schema,
                )
                stored = connection.execute(sa.select(mode)).one()
                if stored != (settings.users, settings.groups):
                    raise RuntimeError(
                        "Storage mode differs from the installed schema."
                    )
            context.configure(connection=connection, **options)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
