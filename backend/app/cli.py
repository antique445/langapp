"""Správcovské príkazy.

Príklady:
    uv run python -m app.cli create-user lukas --name "Lukáš"
    uv run python -m app.cli set-password lukas
"""

import argparse
import getpass
import sys

from sqlalchemy import select

from app.core.config import get_settings
from app.core.db import make_engine, make_sessionmaker
from app.core.security import hash_password
from app.models import User
from app.services import auth


def _ask_password() -> str:
    password = getpass.getpass("Heslo: ")
    if password != getpass.getpass("Heslo znova: "):
        sys.exit("Heslá sa nezhodujú.")
    return password


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create-user", help="Založí nový účet.")
    create.add_argument("username")
    create.add_argument("--name", help="Zobrazované meno (predvolene rovnaké ako username).")

    reset = commands.add_parser("set-password", help="Nastaví nové heslo existujúcemu účtu.")
    reset.add_argument("username")

    args = parser.parse_args(argv)
    db = make_sessionmaker(make_engine(get_settings().database_url))()

    if args.command == "create-user":
        try:
            user = auth.create_user(db, args.username, _ask_password(), args.name)
        except ValueError as error:
            sys.exit(str(error))
        print(f"Účet '{user.username}' bol založený.")
    elif args.command == "set-password":
        user = db.scalar(select(User).where(User.username == args.username.strip().lower()))
        if user is None:
            sys.exit(f"Používateľ '{args.username}' neexistuje.")
        password = _ask_password()
        if len(password) < 8:
            sys.exit("Heslo musí mať aspoň 8 znakov.")
        user.password_hash = hash_password(password)
        db.commit()
        print("Heslo bolo zmenené.")


if __name__ == "__main__":
    main()
