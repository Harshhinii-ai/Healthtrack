from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import crud
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def db_url(tmp_path):
    """A brand-new SQLite file per test, deleted automatically by pytest."""
    return f"sqlite:///{tmp_path / 'test.db'}"


@pytest.fixture
def session_factory(db_url):
    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine, autoflush=False)
    engine.dispose()


@pytest.fixture
def client(session_factory):
    """A test client whose requests use the temporary database, not healthtrack.db."""

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # Not used as a context manager on purpose: that would run the app's startup
    # hook, which creates tables in the real database file.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def clock(monkeypatch):
    """A fake server clock. Each call to tick() moves time forward one hour."""
    state = {"now": datetime(2026, 11, 20, 9, 0, tzinfo=timezone.utc)}

    def tick():
        state["now"] += timedelta(hours=1)

    monkeypatch.setattr(crud, "utc_now", lambda: state["now"])
    return tick
