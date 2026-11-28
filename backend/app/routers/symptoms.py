from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas import SymptomCreate, SymptomOut

router = APIRouter(prefix="/api", tags=["symptoms"])


@router.post("/symptoms", response_model=SymptomOut, status_code=201)
def submit_symptom(payload: SymptomCreate, db: Session = Depends(get_db)):
    # By the time this runs, FastAPI has already validated `payload`.
    # Invalid requests never reach this function, so they are never saved.
    return crud.create_symptom(db, payload)
