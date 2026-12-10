import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from config.asgi import app
from config.database import Base, get_db
from users.auth import get_current_user
from users.models import User


def make_client(logged_in: bool):
    """A test client whose requests use a fresh, empty in-memory database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    def get_test_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = get_test_db
    if logged_in:  # pretend an owner is logged in, so tests don't need a token
        owner = User(id=0, username="owner", full_name="Test Owner", role="owner")
        app.dependency_overrides[get_current_user] = lambda: owner
    return TestClient(app)


@pytest.fixture
def client():
    """Most tests: an owner is already logged in."""
    yield make_client(logged_in=True)
    app.dependency_overrides.clear()


@pytest.fixture
def anon_client():
    """Login tests: nobody is logged in, a real token is needed."""
    yield make_client(logged_in=False)
    app.dependency_overrides.clear()