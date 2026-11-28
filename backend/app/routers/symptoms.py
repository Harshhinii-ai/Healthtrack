from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..models import PATIENT_ID_MAX_LENGTH
from ..schemas import PATIENT_ID_PATTERN, SymptomCreate, SymptomOut, TrendPoint

router = APIRouter(prefix="/api", tags=["symptoms"])

PatientIdPath = Annotated[str, Path(min_length=1, max_length=PATIENT_ID_MAX_LENGTH, pattern=PATIENT_ID_PATTERN)]


@router.post("/symptoms", response_model=SymptomOut, status_code=201)
def submit_symptom(payload: SymptomCreate, db: Session = Depends(get_db)):
    # By the time this runs, FastAPI has already validated `payload`.
    # Invalid requests never reach this function, so they are never saved.
    return crud.create_symptom(db, payload)


@router.get("/patients/{patient_id}/symptoms", response_model=list[SymptomOut])
def get_patient_symptoms(patient_id: PatientIdPath, db: Session = Depends(get_db)):
    # An unknown patient simply has no rows, so this returns [] with status 200.
    return crud.list_symptoms(db, patient_id)


@router.get("/patients/{patient_id}/trend", response_model=list[TrendPoint])
def get_patient_trend(
    patient_id: PatientIdPath,
    days: Annotated[int, Query(ge=1, le=365)] = 30,
    db: Session = Depends(get_db),
):
    return crud.get_trend(db, patient_id, days)
