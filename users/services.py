from sqlalchemy import select

from users.models import User
from users.security import hash_password, verify_password


def get_by_username(db, username: str) -> User | None:
    return db.scalar(select(User).where(User.username == username))


def list_users(db) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))


def create_user(db, data) -> User:
    user = User(
        username=data.username,
        full_name=data.full_name.strip(),
        password_hash=hash_password(data.password),
        role=data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db, user: User, data) -> User:
    changes = data.model_dump(exclude_unset=True)
    if "password" in changes:
        user.password_hash = hash_password(changes.pop("password"))
    for field, value in changes.items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db, username: str, password: str) -> User | None:
    """The user if the username and password are right and the account is on."""
    user = get_by_username(db, username.strip().lower())
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user