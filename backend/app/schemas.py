from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from .models import DESCRIPTION_MAX_LENGTH, PATIENT_ID_MAX_LENGTH

PATIENT_ID_PATTERN = r"^[A-Za-z0-9_-]+$"


class SymptomCreate(BaseModel):
    """What a client may send when logging a symptom.

    - str_strip_whitespace: "  Headache  " becomes "Headache" *before* the length
      checks run, so a whitespace-only description counts as empty.
    - extra="forbid": unknown fields (e.g. a client-chosen "timestamp") are
      rejected instead of silently ignored.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    patient_id: str = Field(min_length=1, max_length=PATIENT_ID_MAX_LENGTH, pattern=PATIENT_ID_PATTERN)
    description: str = Field(min_length=1, max_length=DESCRIPTION_MAX_LENGTH)
    # StrictInt: by default Pydantic would quietly turn "5" into 5 and true into 1.
    # Strict mode only accepts a real JSON integer.
    severity: StrictInt = Field(ge=1, le=10)


class SymptomOut(BaseModel):
    """What the API sends back for a stored symptom log."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: str
    description: str
    severity: int
    timestamp: datetime


class TrendPoint(BaseModel):
    """Average severity for one IST calendar day that has at least one entry."""

    date: date
    average_severity: float
    count: int
