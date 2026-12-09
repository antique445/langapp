"""Prihlásenie, odhlásenie a údaje o prihlásenom používateľovi.

Verejná registrácia neexistuje; účty zakladá správca príkazom
`uv run python -m app.cli create-user`.
"""

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel

from app.api.deps import AppSettings, CurrentUser, DbSession
from app.services import auth

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    username: str
    display_name: str
    ui_locale: str


def _user_out(user) -> UserOut:
    return UserOut(username=user.username, display_name=user.display_name, ui_locale=user.ui_locale)


@router.post("/login", response_model=UserOut)
def login(body: LoginRequest, response: Response, db: DbSession, settings: AppSettings) -> UserOut:
    user = auth.authenticate(db, body.username, body.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Nesprávne meno alebo heslo.")
    token = auth.start_session(db, user, settings.session_days)
    response.set_cookie(
        settings.session_cookie_name,
        token,
        max_age=settings.session_days * 24 * 3600,
        httponly=True,  # JavaScript na stránke k tokenu nemá prístup
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
    )
    return _user_out(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, db: DbSession, settings: AppSettings) -> None:
    token = request.cookies.get(settings.session_cookie_name)
    if token:
        auth.end_session(db, token)
    response.delete_cookie(
        settings.session_cookie_name,
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
    )


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> UserOut:
    return _user_out(user)
