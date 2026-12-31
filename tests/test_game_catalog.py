"""Verify paginated catalog visibility and persistence of favorites."""

from argparse import Namespace
from uuid import uuid4

import pytest
import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811

from alembic import command
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import (
    Account,
    Game,
    GameFavorite,
    GameGroupGrant,
    Group,
    GroupMembership,
)
from quiz_engine.preparation.service import AccessDenied, catalog_page


def test_catalog_visibility_sort_and_pagination(postgres, tmp_path):  # noqa: F811
    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    settings = DatabaseSettings(schema)
    engine = preparation_engine(url, settings)
    path = tmp_path / "config.ini"
    path.write_text(f"[preparation_database]\nschema={schema}\n")
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={path}"])
    config.attributes["database_url"] = url

    def page(session, member_id=None, **options):
        arguments = {
            "moderator": False,
            "favorites_only": False,
            "group_id": None,
            "query": "",
            "sort": "likes",
            "page": 1,
        }
        return catalog_page(session, member_id, **(arguments | options))

    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        with Session(engine) as session, session.begin():
            owner, member = Account(), Account()
            group = Group(name="Groupe privé", status="private")
            other_group = Group(name="Groupe partenaire")
            session.add_all([owner, member, group, other_group])
            session.flush()
            membership = GroupMembership(group_id=group.group_id, member_id=member.id)
            private = Game(owner_group_id=group.group_id, title="Privé", is_public=True)
            shared = Game(
                owner_group_id=other_group.group_id, title="Partagé", is_public=False
            )
            popular = Game(
                owner_id=owner.id,
                title="Zèbre",
                description="Un mot spécial",
                is_public=True,
                like_count=9,
            )
            session.add_all([membership, private, shared, popular])
            session.add_all(
                Game(owner_id=owner.id, title=f"Jeu {index:02}", is_public=True)
                for index in range(50)
            )
            session.flush()
            session.add_all(
                [
                    GameFavorite(account_id=member.id, game_id=private.id),
                    GameGroupGrant(
                        game_id=shared.id, group_id=group.group_id, permission="read"
                    ),
                ]
            )
            session.flush()

            guest = page(session)
            assert len(guest["items"]) == 50 and guest["has_next"]
            assert guest["items"][0]["id"] == popular.id
            assert len(page(session, page=2)["items"]) == 1
            assert page(session, sort="title")["items"][0]["title"] == "Jeu 00"
            assert [row["id"] for row in page(session, query="spécial")["items"]] == [
                popular.id
            ]
            assert not page(session, query="Privé")["items"]
            assert (
                page(session, member.id, moderator=True, query="Privé")["items"][0][
                    "id"
                ]
                == private.id
            )
            assert {
                row["id"]
                for row in page(session, member.id, group_id=group.group_id)["items"]
            } == {private.id, shared.id}

            session.delete(membership)
            session.flush()
            assert not page(session, member.id, favorites_only=True)["items"]
            assert session.get(GameFavorite, (member.id, private.id)) is not None
            with pytest.raises(AccessDenied):
                page(session, member.id, group_id=group.group_id)
            session.add(GroupMembership(group_id=group.group_id, member_id=member.id))
            session.flush()
            assert (
                page(session, member.id, favorites_only=True)["items"][0]["id"]
                == private.id
            )
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
