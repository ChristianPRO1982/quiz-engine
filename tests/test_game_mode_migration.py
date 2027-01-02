"""Migrate old score settings to the five explicit game modes."""

from argparse import Namespace
from uuid import uuid4

import sqlalchemy as sa
from alembic.config import Config
from test_preparation_database import postgres  # noqa: F401, F811

from alembic import command
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine


def test_game_mode_migration(postgres, tmp_path):  # noqa: F811
    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    engine = preparation_engine(url, DatabaseSettings(schema))
    path = tmp_path / "config.ini"
    path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=local\ngroups=local\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={path}"])
    config.attributes["database_url"] = url
    cases = [
        ("score_default", "live_and_final", "game"),
        ("score_default", "final_only", "game_final"),
        ("score_default", "hidden", "game_final"),
        ("score_default", "forbidden", "exam"),
        ("grade_default", "live_and_final", "assessment"),
        ("grade_default", "final_only", "assessment_final"),
        ("grade_default", "hidden", "exam"),
        ("grade_only", "forbidden", "exam"),
    ]
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "20261231_10")
        owner = uuid4()
        with engine.begin() as connection:
            connection.execute(
                sa.text(f"INSERT INTO {schema}.account (id) VALUES (:id)"),
                {"id": owner},
            )
            for index, (score, visibility, _) in enumerate(cases):
                connection.execute(
                    sa.text(
                        f"INSERT INTO {schema}.game "
                        "(id, owner_id, title, score_mode, score_visibility) "
                        "VALUES (:id, :owner, :title, :score, :visibility)"
                    ),
                    {
                        "id": uuid4(),
                        "owner": owner,
                        "title": str(index),
                        "score": score,
                        "visibility": visibility,
                    },
                )
        command.upgrade(config, "head")
        with engine.connect() as connection:
            modes = (
                connection.execute(
                    sa.text(f"SELECT game_mode FROM {schema}.game ORDER BY title")
                )
                .scalars()
                .all()
            )
        assert modes == [item[2] for item in cases]
        command.downgrade(config, "20261231_10")
        command.upgrade(config, "head")
        with engine.connect() as connection:
            assert (
                connection.execute(
                    sa.text(f"SELECT game_mode FROM {schema}.game ORDER BY title")
                )
                .scalars()
                .all()
                == modes
            )
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
