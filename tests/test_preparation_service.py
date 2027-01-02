"""Preparation operations exercised through PostgreSQL."""

from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811

from quiz_engine.contracts.preparation import (
    ConfigurationDescription,
    ConfigurationField,
    ConfigurationIssue,
    ConfigurationValidation,
    PluginDeclaration,
)
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import (
    Account,
    AccountRole,
    Game,
    GameContributor,
    GameStage,
    PluginCatalog,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import (
    AccessDenied,
    Locked,
    acquire_lock,
    create_game,
    game_for_actor,
    list_games,
    remove_stage,
    reorder_stages,
    require_lock,
    save_stage,
    set_contributor,
    synchronize_catalog,
)


class ExamplePlugin:
    def get_declaration(self):
        return PluginDeclaration(
            id="example",
            name="Example",
            version="1.0.0",
            family="presentation",
            configuration=ConfigurationDescription(
                (
                    ConfigurationField(
                        id="title", label="Title", type="text", required=True
                    ),
                )
            ),
        )

    def describe_configuration(self, saved_configuration):
        return self.get_declaration().configuration

    def validate_configuration(self, configuration):
        if configuration.values["title"] == "bad":
            return ConfigurationValidation(
                (ConfigurationIssue("invalid_title", "Invalid title", "title"),)
            )
        return ConfigurationValidation()


def test_save_permissions_order_and_lock(postgres, tmp_path):  # noqa: F811
    from argparse import Namespace

    from alembic.config import Config

    from alembic import command

    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    settings = DatabaseSettings(schema)
    engine = preparation_engine(url, settings)
    path = tmp_path / "config.ini"
    path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=local\ngroups=local\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={path}"])
    config.attributes["database_url"] = url
    registry = PreparationRegistry([ExamplePlugin()])
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        with Session(engine) as session, session.begin():
            owner, contributor, stranger = Account(), Account(), Account()
            session.add_all([owner, contributor, stranger])
            session.flush()
            game = create_game(session, owner.id, " Example ")
            assert game.title == "Example"
            session.add(GameContributor(game_id=game.id, account_id=contributor.id))
            synchronize_catalog(session, registry)
            session.flush()
            session.get(PluginCatalog, "example").validated = True
            game_id, owner_id, contributor_id, stranger_id = (
                game.id,
                owner.id,
                contributor.id,
                stranger.id,
            )
        with Session(engine) as session, session.begin():
            assert [item.id for item in list_games(session, owner_id)] == [game_id]
            assert [item.id for item in list_games(session, contributor_id)] == [
                game_id
            ]
            assert list_games(session, stranger_id) == []
            game = game_for_actor(session, game_id, owner_id, write=True)
            acquire_lock(session, game, owner_id)
            with pytest.raises(Locked):
                acquire_lock(session, game, contributor_id)
            with pytest.raises(AccessDenied):
                game_for_actor(session, game_id, stranger_id, write=True)
            require_lock(session, game, owner_id)
            invalid = save_stage(session, game, registry, "example", {})
            assert invalid.verification_state == "invalid"
            plugin = registry.plugins["example"]
            original_validation = plugin.validate_configuration

            def unavailable(configuration):
                raise RuntimeError("Plugin unavailable")

            plugin.validate_configuration = unavailable
            pending = save_stage(session, game, registry, "example", {"title": "Retry"})
            assert pending.verification_state == "pending"
            assert pending.verified_plugin_version is None
            plugin.validate_configuration = original_validation
            save_stage(
                session, game, registry, "example", {"title": "Retry"}, pending.id
            )
            assert pending.verification_state == "valid"
            first = save_stage(session, game, registry, "example", {"title": "First"})
            second = save_stage(session, game, registry, "example", {"title": "Second"})
            ids = [second.id, first.id, pending.id, invalid.id]
            reorder_stages(session, game, ids)
        with Session(engine) as session, session.begin():
            game = game_for_actor(session, game_id, contributor_id)
            assert [stage.id for stage in game.stages] == ids
            assert (
                session.scalar(sa.select(sa.func.count()).select_from(GameStage)) == 4
            )
            remove_stage(session, game, ids[1])
        with Session(engine) as session:
            game = game_for_actor(session, game_id, contributor_id)
            assert [stage.id for stage in game.stages] == [ids[0], ids[2], ids[3]]
            assert [stage.position for stage in game.stages] == [0, 1, 2]
        with Session(engine) as session, session.begin():
            with pytest.raises(AccessDenied):
                set_contributor(
                    session, game_id, stranger_id, stranger_id, enabled=True
                )
            set_contributor(session, game_id, owner_id, stranger_id, enabled=True)
            set_contributor(session, game_id, owner_id, stranger_id, enabled=True)
            assert (
                game_for_actor(session, game_id, stranger_id, write=True).id == game_id
            )
            set_contributor(session, game_id, owner_id, stranger_id, enabled=False)
            with pytest.raises(AccessDenied):
                game_for_actor(session, game_id, stranger_id, write=True)
            session.add(AccountRole(account_id=stranger_id, role="moderator"))
            session.flush()
            set_contributor(session, game_id, stranger_id, stranger_id, enabled=True)
            assert (
                game_for_actor(session, game_id, stranger_id, write=True).id == game_id
            )
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )


def test_shared_group_permissions(postgres, tmp_path):  # noqa: F811
    from argparse import Namespace

    from alembic.config import Config

    from alembic import command
    from quiz_engine.preparation.models import GameGroupGrant, Group

    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    settings = DatabaseSettings(schema, users="shared", groups="shared")
    engine = preparation_engine(url, settings)
    path = tmp_path / "config.ini"
    path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=shared\ngroups=shared\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={path}"])
    config.attributes["database_url"] = url
    shared_owner, shared_member = uuid4(), uuid4()
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
            connection.execute(
                sa.text("INSERT INTO users.users (id) VALUES (:a), (:b)"),
                {"a": shared_owner, "b": shared_member},
            )
        command.upgrade(config, "head")
        with Session(engine) as session, session.begin():
            owner = Account(shared_user_id=shared_owner)
            member = Account(shared_user_id=shared_member)
            group = Group(name=schema)
            other_group = Group(name=f"{schema}_owner")
            session.add_all([owner, member, group, other_group])
            session.flush()
            game = Game(owner_group_id=other_group.group_id, title="Shared")
            session.add(game)
            session.flush()
            session.add(
                GameGroupGrant(
                    game_id=game.id, group_id=group.group_id, permission="read"
                )
            )
            session.execute(
                sa.text(
                    "INSERT INTO common.g_group_user (group_id, member_id) "
                    "VALUES (:group_id, :member_id)"
                ),
                {"group_id": group.group_id, "member_id": shared_member},
            )
            game_id, member_id, group_id = game.id, member.id, group.group_id
        with Session(engine) as session, session.begin():
            assert [
                game.id for game in list_games(session, member_id, shared_groups=True)
            ] == [game_id]
            assert (
                game_for_actor(session, game_id, member_id, shared_groups=True).id
                == game_id
            )
            with pytest.raises(AccessDenied):
                game_for_actor(
                    session, game_id, member_id, write=True, shared_groups=True
                )
        with admin.begin() as connection:
            connection.execute(
                sa.text("DELETE FROM common.g_groups WHERE group_id = :group_id"),
                {"group_id": group_id},
            )
            connection.execute(
                sa.text("DELETE FROM users.users WHERE id IN (:a, :b)"),
                {"a": shared_owner, "b": shared_member},
            )
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
