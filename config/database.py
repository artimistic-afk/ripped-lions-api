from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import DeclarativeBase

from config.settings import settings

engine = create_engine(settings.database_url, connect_args={"connect_timeout": 3})


def database_is_up() -> bool:
    """Return True if the database answers a simple query."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except OperationalError:
        return False

class Base(DeclarativeBase):
    """Every app's models inherit from this, so SQLAlchemy knows all the tables."""