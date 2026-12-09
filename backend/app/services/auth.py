"""Prihlasovanie: overenie hesla a správa sessions."""

from datetime import timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.db import utcnow
from app.core.security import (
    dummy_verify,
    hash_password,
    hash_token,
    new_session_token,
    verify_password,
)
from app.models import AuthSession, User


def create_user(db: Session, username: str, password: str, display_name: str | None = None) -> User:
    username = username.strip().lower()
    if not username:
        raise ValueError("Používateľské meno nesmie byť prázdne.")
    if len(password) < 8:
        raise ValueError("Heslo musí mať aspoň 8 znakov.")
    if db.scalar(select(User).where(User.username == username)):
        raise ValueError(f"Používateľ '{username}' už existuje.")
    user = User(
        username=username,
        display_name=display_name or username,
        password_hash=hash_password(password),
    )
    db.add(user)
    db.commit()
    return user


def authenticate(db: Session, username: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.username == username.strip().lower()))
    if user is None:
        dummy_verify()
        return None
    return user if verify_password(password, user.password_hash) else None


def start_session(db: Session, user: User, days: int) -> str:
    """Vytvorí session a vráti token pre cookie (v databáze zostane len jeho hash)."""
    token = new_session_token()
    db.add(
        AuthSession(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=utcnow() + timedelta(days=days),
        )
    )
    # Pri tejto príležitosti upraceme staré sessions.
    db.execute(delete(AuthSession).where(AuthSession.expires_at < utcnow()))
    db.commit()
    return token


def user_for_token(db: Session, token: str) -> User | None:
    session = db.scalar(select(AuthSession).where(AuthSession.token_hash == hash_token(token)))
    if session is None or session.expires_at < utcnow():
        return None
    return session.user


def end_session(db: Session, token: str) -> None:
    db.execute(delete(AuthSession).where(AuthSession.token_hash == hash_token(token)))
    db.commit()
