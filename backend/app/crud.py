from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import SymptomLog
from .schemas import SymptomCreate


def create_symptom(db: Session, data: SymptomCreate) -> SymptomLog:
    log = SymptomLog(
        patient_id=data.patient_id,
        description=data.description,
        severity=data.severity,
    )
    db.add(log)
    db.commit()
    db.refresh(log)  # reload so id and timestamp set by the database are filled in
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
