"""Spoločné závislosti endpointov."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import get_db
from app.models import User
from app.services import auth


def app_settings(request: Request) -> Settings:
    """Nastavenia, s ktorými bola aplikácia zostavená (v testoch sa líšia od globálnych)."""
    return request.app.state.settings


DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(app_settings)]


def current_user(request: Request, db: DbSession, settings: AppSettings) -> User:
    """Prihlásený používateľ podľa session cookie; inak 401."""
    token = request.cookies.get(settings.session_cookie_name)
    user = auth.user_for_token(db, token) if token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Nie si prihlásený.")
    return user


CurrentUser = Annotated[User, Depends(current_user)]
