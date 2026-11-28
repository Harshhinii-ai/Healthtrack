from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, Integer, String, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


# Field limits, shared by the API validation (schemas.py) and its error messages.
PATIENT_ID_MAX_LENGTH = 64
DESCRIPTION_MAX_LENGTH = 500


class UTCDateTime(TypeDecorator):
    """Stores datetimes in UTC and always returns them as timezone-aware UTC.

    SQLite has no timezone support: it would hand back a "naive" datetime with
    no timezone attached, and a browser would then misread it as local time.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        # A datetime without a timezone is ambiguous; refuse it rather than guess.
        if value.tzinfo is None:
            raise ValueError("Timestamps must be timezone-aware")
        return value.astimezone(timezone.utc).replace(tzinfo=None)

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
    patient_id: Mapped[str] = mapped_column(String(PATIENT_ID_MAX_LENGTH), index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(DESCRIPTION_MAX_LENGTH), nullable=False)
    severity: Mapped[int] = mapped_column(Integer, nullable=False)
    # Set by the server in crud.create_symptom, never by the client.
    timestamp: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
