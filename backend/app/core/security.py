"""Heslá a tokeny prihlásenia."""

import hashlib
import secrets

from pwdlib import PasswordHash

# Argon2 – odporúčaný algoritmus na hashovanie hesiel.
_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_hash.verify(password, password_hash)


def dummy_verify() -> None:
    """Overenie naprázdno, aby neexistujúci účet neprezradil kratší čas odpovede."""
    _password_hash.verify("x", _DUMMY_HASH)


_DUMMY_HASH = hash_password("dummy-password")


def new_session_token() -> str:
    """Náhodný token, ktorý dostane prehliadač v cookie."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """V databáze držíme len hash tokenu; únik databázy tak neprezradí platné sessions."""
    return hashlib.sha256(token.encode()).hexdigest()
