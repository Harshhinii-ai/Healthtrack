import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Always backend/healthtrack.db, whichever folder the server is started from.
# (A relative "./healthtrack.db" would silently create a new, empty database
# when started from another folder, which looks like data loss.)
DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "healthtrack.db"
DATABASE_URL = os.environ.get("HEALTHTRACK_DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")

# check_same_thread=False: FastAPI may handle a request on a different thread
# than the one that opened the SQLite connection. Each request still gets its
# own session (see get_db), so connections are never shared between requests.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    """Create any missing tables. Existing tables and their data are left untouched."""
    from . import models  # noqa: F401  (registers the models on Base)

    Base.metadata.create_all(bind=engine)


def get_db():
    """Give each request its own session and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
