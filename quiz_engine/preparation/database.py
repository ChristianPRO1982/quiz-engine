"""PostgreSQL configuration for game preparation."""

import os
import re
from configparser import ConfigParser
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL, make_url

APP_SCHEMA = "preparation_schema"
GROUP_SCHEMA = "preparation_groups"


@dataclass(frozen=True)
class DatabaseSettings:
    schema: str
    users: str = "local"
    groups: str = "local"

    def __post_init__(self) -> None:
        if (
            not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", self.schema)
            or self.schema.startswith("pg_")
            or self.schema in {"public", "information_schema", "users", "common"}
        ):
            raise ValueError("Invalid or reserved preparation schema.")
        if (self.users, self.groups) not in {
            ("local", "local"),
            ("shared", "local"),
            ("shared", "shared"),
        }:
            raise ValueError("Unsupported combination of users and groups.")

    @classmethod
    def load(cls, path: str | Path = "config.ini") -> "DatabaseSettings":
        config = ConfigParser(interpolation=None)
        with Path(path).open(encoding="utf-8") as file:
            config.read_file(file)
        return cls(**config["preparation_database"])

    @property
    def group_schema(self) -> str:
        return "common" if self.groups == "shared" else self.schema


def preparation_engine(database_url: str | URL, settings: DatabaseSettings) -> Engine:
    url = make_url(database_url)
    if url.get_backend_name() != "postgresql":
        raise ValueError("Game preparation requires PostgreSQL.")
    if url.drivername == "postgresql":
        url = url.set(drivername="postgresql+psycopg")
    return create_engine(
        url,
        pool_pre_ping=True,
        execution_options={
            "schema_translate_map": {
                APP_SCHEMA: settings.schema,
                GROUP_SCHEMA: settings.group_schema,
            }
        },
    )


def database_url_from_environment() -> URL:
    """Read connection settings and the password supplied as a secret file."""
    names = ("DB_USER", "DB_NAME", "DB_HOST", "DB_PORT")
    missing = [name for name in names if not os.environ.get(name)]
    if missing:
        raise RuntimeError(f"Missing database settings: {', '.join(missing)}")
    secret_path = os.environ.get("DB_PASSWORD_FILE") or os.environ.get(
        "DB_PASSWORD_FILE_HOST"
    )
    if not secret_path:
        raise RuntimeError("Missing DB_PASSWORD_FILE or DB_PASSWORD_FILE_HOST.")
    password = Path(secret_path).read_text(encoding="utf-8").rstrip("\r\n")
    return URL.create(
        drivername=os.environ.get("DB_SCHEME", "postgresql+psycopg"),
        username=os.environ["DB_USER"],
        password=password,
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"],
    )
