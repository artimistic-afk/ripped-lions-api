"""Who is calling? Used by every protected endpoint."""

from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from config.database import DbSession
from users import services
from users.models import User
from users.security import read_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DbSession):
    """Read the token and find the user. No valid token -> 401."""
    username = read_token(token)
    user = services.get_by_username(db, username) if username else None
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Not logged in, or the login has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_owner(user: CurrentUser) -> User:
    """Only the owner may continue. Staff -> 403."""
    if user.role != "owner":
        raise HTTPException(status_code=403, detail="Only the owner can do this")
    return user