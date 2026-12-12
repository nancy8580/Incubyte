"""Shared isolated database, API client, and model factory fixtures."""

from collections.abc import Callable
from datetime import datetime, timezone
from decimal import Decimal
from itertools import count
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.database import build_engine, build_session_factory
from app.main import create_app
from app.models import Base, Event, EventCategory, User, UserRole

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


@pytest.fixture(scope="session")
def test_database_url(tmp_path_factory: pytest.TempPathFactory) -> str:
    """Give this pytest run its own file-backed SQLite database."""
    database_path: Path = tmp_path_factory.mktemp("event-ticket-tests") / "test.db"
    return f"sqlite:///{database_path.as_posix()}"


@pytest.fixture(scope="session")
def test_engine(test_database_url: str) -> Engine:
    """Create schema once per run, then dispose and remove the test database."""
    engine = build_engine(test_database_url)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine: Engine) -> Session:
    """Provide a clean session per test against this run's isolated database."""
    with Session(test_engine) as cleanup_session:
        for table in reversed(Base.metadata.sorted_tables):
            cleanup_session.execute(table.delete())
        cleanup_session.commit()

    session = Session(test_engine)
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        with Session(test_engine) as cleanup_session:
            for table in reversed(Base.metadata.sorted_tables):
                cleanup_session.execute(table.delete())
            cleanup_session.commit()


@pytest.fixture
def client(test_database_url: str, db_session: Session) -> TestClient:
    """Provide a TestClient wired to the isolated database for this run."""
    test_app = create_app(
        Settings(database_url=test_database_url, secret_key=TEST_SECRET_KEY)
    )
    with TestClient(test_app) as test_client:
        yield test_client
    test_app.state.engine.dispose()


@pytest.fixture
def user_factory(db_session: Session) -> Callable[..., User]:
    """Return a helper that persists a normal user with unique test email."""
    email_counter = count(1)

    def create_user(**overrides: object) -> User:
        values: dict[str, object] = {
            "email": f"user-{next(email_counter)}@example.test",
            "password_hash": "test-password-hash",
            "role": UserRole.USER,
        }
        values.update(overrides)
        user = User(**values)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return create_user


@pytest.fixture
def admin_factory(user_factory: Callable[..., User]) -> Callable[..., User]:
    """Return a helper that persists an admin without public signup logic."""
    def create_admin(**overrides: object) -> User:
        return user_factory(role=UserRole.ADMIN, **overrides)

    return create_admin


@pytest.fixture
def event_factory(db_session: Session) -> Callable[..., Event]:
    """Return a helper that persists a valid event with overridable fields."""
    event_counter = count(1)

    def create_event(**overrides: object) -> Event:
        values: dict[str, object] = {
            "event_code": f"EVT-{next(event_counter):03d}",
            "name": "Sample event",
            "venue": "Main Hall",
            "category": EventCategory.CONCERT,
            "starts_at": datetime(2027, 1, 1, 10, tzinfo=timezone.utc),
            "ticket_price": Decimal("25.00"),
            "seats_available": 20,
        }
        values.update(overrides)
        event = Event(**values)
        db_session.add(event)
        db_session.commit()
        db_session.refresh(event)
        return event

    return create_event
