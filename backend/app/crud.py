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
