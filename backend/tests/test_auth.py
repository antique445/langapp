from datetime import timedelta

import pytest

from app.core.db import utcnow
from app.models import AuthSession
from app.services import auth


def login(client, username="lukas", password="tajne-heslo"):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def test_me_requires_login(client):
    assert client.get("/api/auth/me").status_code == 401


def test_login_and_me(client, user):
    response = login(client, username="  LUKAS ")  # meno nezávisí od veľkosti písmen a medzier
    assert response.status_code == 200
    cookie = response.headers["set-cookie"]
    assert "linguara_session=" in cookie
    assert "HttpOnly" in cookie

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json() == {"username": "lukas", "display_name": "Lukáš", "ui_locale": "sk"}


def test_wrong_password(client, user):
    assert login(client, password="zle-heslo").status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_unknown_user(client, user):
    assert login(client, username="nikto").status_code == 401


def test_logout_ends_session(client, user, db):
    login(client)
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401
    assert db.query(AuthSession).count() == 0


def test_expired_session_is_rejected(client, user, db):
    login(client)
    session = db.query(AuthSession).one()
    session.expires_at = utcnow() - timedelta(minutes=1)
    db.commit()
    assert client.get("/api/auth/me").status_code == 401


def test_token_is_stored_hashed(client, user, db):
    token = login(client).cookies["linguara_session"]
    assert db.query(AuthSession).one().token_hash != token


def test_create_user_validation(db, user):
    with pytest.raises(ValueError):
        auth.create_user(db, "lukas", "ine-heslo-123")  # duplicitné meno
    with pytest.raises(ValueError):
        auth.create_user(db, "jana", "kratke")  # krátke heslo
