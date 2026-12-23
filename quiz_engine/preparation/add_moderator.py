"""Attribuer le rôle de modérateur à un compte autonome existant."""

import argparse
import sys

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from quiz_engine.preparation.accounts import find_local_account
from quiz_engine.preparation.database import (
    DatabaseSettings,
    database_url_from_environment,
    preparation_engine,
)
from quiz_engine.preparation.models import AccountRole


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pseudo", help="Pseudo du compte existant")
    args = parser.parse_args()
    try:
        settings = DatabaseSettings.load()
        if settings.users != "local":
            print("Cette commande nécessite le mode autonome.", file=sys.stderr)
            return 1
        engine = preparation_engine(database_url_from_environment(), settings)
        try:
            with Session(engine) as session, session.begin():
                profile = find_local_account(session, args.pseudo)
                if (
                    profile is None
                    or not profile.enabled
                    or profile.username is None
                    or profile.username.lower() != args.pseudo.strip().lower()
                ):
                    print("Compte actif introuvable pour ce pseudo.", file=sys.stderr)
                    return 1
                result = session.execute(
                    insert(AccountRole)
                    .values(account_id=profile.account_id, role="moderator")
                    .on_conflict_do_nothing(
                        index_elements=[AccountRole.account_id, AccountRole.role]
                    )
                    .returning(AccountRole.account_id)
                )
                created = result.scalar_one_or_none() is not None
                username = profile.username
            if created:
                print(f"Le rôle de modérateur a été attribué à {username}.")
            else:
                print(f"{username} est déjà modérateur.")
            return 0
        finally:
            engine.dispose()
    except (OSError, ValueError, RuntimeError, SQLAlchemyError) as exc:
        print(
            f"Impossible d’attribuer le rôle : {type(exc).__name__}.", file=sys.stderr
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
