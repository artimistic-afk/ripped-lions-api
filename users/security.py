"""Passwords and login tokens."""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from config.settings import settings

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    """Scramble a password so the real one is never stored."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    """Does this password match the stored hash?"""
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_token(username: str) -> str:
    """A signed 'entry pass' that says who you are and when it expires."""
    expires = datetime.now(UTC) + timedelta(minutes=settings.token_minutes)
    payload = {"sub": username, "exp": expires}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def read_token(token: str) -> str | None:
    """The username inside a valid token, or None if it's fake or expired."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
    return payload.get("sub")