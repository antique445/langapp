from sqlalchemy import select

from app import cli
from app.core.config import Settings
from app.core.db import Base, make_engine, make_sessionmaker
from app.models import User
from app.services import auth


def test_create_user_command(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    Base.metadata.create_all(make_engine(url))
    monkeypatch.setattr(cli, "get_settings", lambda: Settings(database_url=url))
    monkeypatch.setattr(cli.getpass, "getpass", lambda prompt: "dlhe-heslo-123")

    cli.main(["create-user", "Jana", "--name", "Jana N."])

    with make_sessionmaker(make_engine(url))() as db:
        user = db.scalar(select(User))
        assert (user.username, user.display_name) == ("jana", "Jana N.")
        assert auth.authenticate(db, "jana", "dlhe-heslo-123") is not None
