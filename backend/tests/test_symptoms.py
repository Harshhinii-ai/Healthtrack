"""Backend tests for HealthTrack.

All patient data is fictional. Each test gets its own temporary database
(see conftest.py), so tests can't affect each other or the real data.
"""
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app import crud
from app.main import app
from app.models import SymptomLog

VALID = {"patient_id": "P-1001", "description": "Mild headache", "severity": 4}
SEVERITY_ERROR = "Severity must be a whole number from 1 to 10."


def submit(client, **changes):
    return client.post("/api/symptoms", json={**VALID, **changes})


def history(client, patient_id="P-1001"):
    return client.get(f"/api/patients/{patient_id}/symptoms")


def count_rows(session_factory) -> int:
    with session_factory() as db:
        return db.scalar(select(func.count()).select_from(SymptomLog))


# ---------------------------------------------------------------- submitting

def test_valid_symptom_is_created(client):  # required test 1
    res = submit(client, description="  Mild headache  ")

    assert res.status_code == 201
    body = res.json()
    assert body["id"] > 0
    assert body["patient_id"] == "P-1001"
    assert body["description"] == "Mild headache"  # surrounding spaces stripped
    assert body["severity"] == 4
    assert body["timestamp"].endswith("Z")  # UTC, set by the server


def test_empty_description_is_rejected(client):  # required test 2
    res = submit(client, description="")

    assert res.status_code == 422
    assert res.json()["error"] == "Description must not be empty."


def test_whitespace_only_description_is_rejected(client):  # required test 3
    res = submit(client, description="   \n\t ")

    assert res.status_code == 422
    assert res.json()["error"] == "Description must not be empty."


def test_severity_zero_is_rejected(client):  # required test 4
    res = submit(client, severity=0)

    assert res.status_code == 422
    assert res.json()["error"] == SEVERITY_ERROR


def test_severity_eleven_is_rejected(client):  # required test 5
    res = submit(client, severity=11)

    assert res.status_code == 422
    assert res.json()["error"] == SEVERITY_ERROR


@pytest.mark.parametrize("bad_severity", ["5", 5.5, True])
def test_wrong_severity_types_are_rejected(client, bad_severity):  # required test 6
    res = submit(client, severity=bad_severity)

    assert res.status_code == 422
    assert res.json()["error"] == SEVERITY_ERROR


@pytest.mark.parametrize("missing_field", ["patient_id", "description", "severity"])
def test_missing_fields_are_rejected(client, missing_field):  # required test 7
    payload = {k: v for k, v in VALID.items() if k != missing_field}

    res = client.post("/api/symptoms", json=payload)

    assert res.status_code == 422
    assert res.json()["error"] == f"{missing_field} is required."


@pytest.mark.parametrize("blank_id", ["", "   "])
def test_empty_patient_id_is_rejected(client, blank_id):  # required test 8
    res = submit(client, patient_id=blank_id)

    assert res.status_code == 422
    assert res.json()["error"] == "Patient ID must not be empty."


@pytest.mark.parametrize("severity", [1, 10])
def test_severity_boundaries_are_accepted(client, severity):
    assert submit(client, severity=severity).status_code == 201


def test_client_cannot_set_timestamp(client):
    res = submit(client, timestamp="2020-01-01T00:00:00Z")

    assert res.status_code == 422
    assert res.json()["error"] == "timestamp is not an accepted field."


def test_description_over_500_characters_is_rejected(client):
    assert submit(client, description="x" * 501).status_code == 422


def test_malformed_json_is_rejected(client):
    res = client.post(
        "/api/symptoms", content="{not json", headers={"Content-Type": "application/json"}
    )

    assert res.status_code == 422
    assert res.json()["error"] == "Request body is not valid JSON."


def test_rejected_entries_are_not_persisted(client, session_factory):  # required test 14
    bad_payloads = [
        {**VALID, "description": ""},
        {**VALID, "description": "   "},
        {**VALID, "severity": 0},
        {**VALID, "severity": 11},
        {**VALID, "severity": "5"},
        {**VALID, "severity": 5.5},
        {**VALID, "severity": True},
        {**VALID, "patient_id": ""},
        {"description": "No patient or severity"},
    ]
    for payload in bad_payloads:
        assert client.post("/api/symptoms", json=payload).status_code == 422

    assert count_rows(session_factory) == 0
    assert history(client).json() == []


def test_unexpected_error_returns_generic_message(client, monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("database file is locked at /secret/path")

    monkeypatch.setattr(crud, "create_symptom", broken)
    safe_client = TestClient(app, raise_server_exceptions=False)

    res = safe_client.post("/api/symptoms", json=VALID)

    assert res.status_code == 500
    assert res.json() == {"error": "Something went wrong on our side. Please try again."}
    assert "secret" not in res.text


# ---------------------------------------------------------------- history

def test_five_logs_stored_and_retrieved_with_unique_timestamps(client, clock):  # required test 9
    for severity in [3, 5, 4, 6, 2]:
        clock()
        assert submit(client, severity=severity).status_code == 201

    logs = history(client).json()

    assert len(logs) == 5
    assert len({log["timestamp"] for log in logs}) == 5
    assert [log["severity"] for log in logs] == [3, 5, 4, 6, 2]


def test_history_is_filtered_by_patient(client):  # required test 10
    submit(client, patient_id="P-1001", description="Headache")
    submit(client, patient_id="P-1001", description="Fatigue")

    logs = history(client, "P-1001").json()

    assert [log["description"] for log in logs] == ["Headache", "Fatigue"]
    assert all(log["patient_id"] == "P-1001" for log in logs)


def test_other_patients_records_are_excluded(client):  # required test 11
    submit(client, patient_id="P-1001", description="Headache")
    submit(client, patient_id="P-1002", description="Cough")
    submit(client, patient_id="P-1003", description="Back pain")

    logs = history(client, "P-1002").json()

    assert len(logs) == 1
    assert logs[0]["description"] == "Cough"


def test_history_is_in_ascending_timestamp_order(client, session_factory):  # required test 12
    # Insert directly with explicit times, deliberately out of order, plus two
    # entries sharing a timestamp to exercise the id tie-break.
    def at(day):
        return datetime(2026, 11, day, 9, 0, tzinfo=timezone.utc)

    with session_factory() as db:
        db.add_all([
            SymptomLog(patient_id="P-1001", description="third", severity=5, timestamp=at(22)),
            SymptomLog(patient_id="P-1001", description="first", severity=5, timestamp=at(20)),
            SymptomLog(patient_id="P-1001", description="second-a", severity=5, timestamp=at(21)),
            SymptomLog(patient_id="P-1001", description="second-b", severity=5, timestamp=at(21)),
        ])
        db.commit()

    logs = history(client).json()

    assert [log["description"] for log in logs] == ["first", "second-a", "second-b", "third"]


def test_empty_history_returns_empty_list(client):  # required test 13
    res = history(client, "P-9999")

    assert res.status_code == 200
    assert res.json() == []


def test_malformed_patient_id_in_url_is_rejected(client):
    assert history(client, "bad id").status_code == 422


def test_data_persists_across_new_database_sessions(client, db_url):  # required test 15
    submit(client, description="Saved before restart")

    # A completely new engine and session, as if the backend had restarted.
    fresh_engine = create_engine(db_url)
    with Session(fresh_engine) as db:
        rows = db.scalars(select(SymptomLog)).all()
    fresh_engine.dispose()

    assert [row.description for row in rows] == ["Saved before restart"]


# ---------------------------------------------------------------- CORS

def test_cors_allows_only_the_frontend_origin(client):
    def preflight(origin):
        return client.options(
            "/api/symptoms",
            headers={"Origin": origin, "Access-Control-Request-Method": "POST"},
        )

    allowed = preflight("http://localhost:5173")
    blocked = preflight("http://evil.example")

    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "access-control-allow-origin" not in blocked.headers
