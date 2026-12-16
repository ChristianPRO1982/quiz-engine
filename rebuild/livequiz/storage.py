from pathlib import Path
from uuid import UUID

import psycopg
from psycopg.types.json import Jsonb


class PostgresResults:
    def __init__(self, database_url: str):
        self.database_url = database_url

    async def save(self, session_id: UUID, code: str, players: list[dict]) -> None:
        connection = await psycopg.AsyncConnection.connect(
            self.database_url, connect_timeout=5
        )
        async with connection:
            await connection.execute(
                """
                INSERT INTO livequiz_v2.results (session_id, code, players)
                VALUES (%s, %s, %s)
                ON CONFLICT (session_id) DO NOTHING
                """,
                (session_id, code, Jsonb(players)),
            )


SCHEMA = Path(__file__).with_name("schema.sql")


def migrate(database_url: str) -> None:
    with psycopg.connect(database_url, connect_timeout=5) as connection:
        connection.execute(SCHEMA.read_text(encoding="utf-8"))


if __name__ == "__main__":
    import os

    migrate(os.environ["LIVEQUIZ_DATABASE_URL"])
