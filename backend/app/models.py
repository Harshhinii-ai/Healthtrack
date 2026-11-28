from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, Integer, String, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def utc_now() -> datetime:
    """The server's clock. Tests patch this to control time instead of sleeping."""
    return datetime.now(timezone.utc)


class UTCDateTime(TypeDecorator):
    """Stores datetimes in UTC and always returns them as timezone-aware UTC.

    SQLite has no timezone support: it would hand back a "naive" datetime with
    no timezone attached, and a browser would then misread it as local time.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is not None:
            value = value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    def process_result_value(self, value, dialect):
        if value is not None:
            value = value.replace(tzinfo=timezone.utc)
        return value


class SymptomLog(Base):
    __tablename__ = "symptom_logs"
    # Database-level safety net: even if validation in the API were bypassed,
    # SQLite itself refuses an out-of-range severity or a blank description.
    __table_args__ = (
        CheckConstraint("severity BETWEEN 1 AND 10", name="ck_severity_range"),
        CheckConstraint("length(trim(description)) > 0", name="ck_description_not_blank"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    severity: Mapped[int] = mapped_column(Integer, nullable=False)
    # Set by the server, never by the client, so a patient can't back-date entries.
    timestamp: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False, default=utc_now)
