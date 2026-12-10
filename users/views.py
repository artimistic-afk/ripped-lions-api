from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from config.database import DbSession
from users import services
from users.auth import CurrentUser
from users.security import create_token
from users.serializers import Token, UserCreate, UserOut, UserUpdate


def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession):
    user = services.authenticate(db, form.username, form.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    return Token(access_token=create_token(user.username))


def me(user: CurrentUser) -> UserOut:
    return user


def list_users(db: DbSession) -> list[UserOut]:
    return services.list_users(db)


def create_user(data: UserCreate, db: DbSession) -> UserOut:
    if services.get_by_username(db, data.username):
        raise HTTPException(status_code=409, detail="Username already taken")
    return services.create_user(db, data)


def update_user(
    username: str, data: UserUpdate, db: DbSession, current: CurrentUser
) -> UserOut:
    user = services.get_by_username(db, username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current.id and (data.role == "staff" or data.is_active is False):
        raise HTTPException(
            status_code=400, detail="You can't remove your own owner access"
        )
    return services.update_user(db, user, data)