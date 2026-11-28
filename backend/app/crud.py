from collections import defaultdict
from datetime import datetime, time, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import SymptomLog
from .schemas import SymptomCreate, TrendPoint

# India Standard Time is a fixed UTC+05:30 with no daylight saving, so a fixed
# offset is exact and needs no timezone database.
IST = timezone(timedelta(hours=5, minutes=30), "IST")


def utc_now() -> datetime:
    """The server's clock. Tests replace this to control time without sleeping."""
    return datetime.now(timezone.utc)


def create_symptom(db: Session, data: SymptomCreate) -> SymptomLog:
    log = SymptomLog(
        patient_id=data.patient_id,
        description=data.description,
        severity=data.severity,
        # The server stamps the time, so a patient can't back-date an entry.
        timestamp=utc_now(),
    )
    db.add(log)
    db.commit()
    db.refresh(log)  # reload so the id assigned by the database is filled in
    return log


def list_symptoms(db: Session, patient_id: str) -> list[SymptomLog]:
    # Oldest first. `id` breaks ties when two entries share a timestamp, so the
    # order is the same on every request (deterministic).
    query = (
        select(SymptomLog)
        .where(SymptomLog.patient_id == patient_id)
        .order_by(SymptomLog.timestamp.asc(), SymptomLog.id.asc())
    )
    return list(db.scalars(query))


def get_trend(db: Session, patient_id: str, days: int = 30) -> list[TrendPoint]:
    """Average severity per IST calendar day for the last `days` days, including today.

    Timestamps are stored in UTC, but a patient in India thinks in IST days: an
    entry at 00:30 IST on the 21st is 19:00 UTC on the 20th, and must count
    towards the 21st. Days without entries are left out (not reported as 0).
    """
    today_ist = utc_now().astimezone(IST).date()
    first_day = today_ist - timedelta(days=days - 1)
    window_start = datetime.combine(first_day, time.min, tzinfo=IST)
    window_end = datetime.combine(today_ist + timedelta(days=1), time.min, tzinfo=IST)

    query = (
        select(SymptomLog.timestamp, SymptomLog.severity)
        .where(SymptomLog.patient_id == patient_id)
        .where(SymptomLog.timestamp >= window_start)
        .where(SymptomLog.timestamp < window_end)
    )
    severities_by_day = defaultdict(list)
    for timestamp, severity in db.execute(query):
        severities_by_day[timestamp.astimezone(IST).date()].append(severity)

    return [
        TrendPoint(
            date=day,
            average_severity=round(sum(values) / len(values), 2),
            count=len(values),
        )
        for day, values in sorted(severities_by_day.items())
    ]
