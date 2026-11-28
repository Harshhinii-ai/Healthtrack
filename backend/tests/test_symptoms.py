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


def test_missing_body_is_rejected_with_readable_message(client):
    res = client.post("/api/symptoms")

    assert res.status_code == 422
    assert res.json()["error"] == "Request body is required."


@pytest.mark.parametrize("field", ["patient_id", "description"])
def test_non_text_fields_are_rejected(client, field):
    res = submit(client, **{field: None})

    assert res.status_code == 422
    assert res.json()["error"] == f"{field} must be text."


def test_unknown_route_uses_same_error_shape(client):
    res = client.get("/api/does-not-exist")

    assert res.status_code == 404
    assert res.json() == {"error": "Not Found"}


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


def test_server_error_response_still_has_cors_header(client, monkeypatch):
    # Without the CORS header the browser hides the 500 from our frontend and
    # reports a generic network failure instead of "the server had a problem".
    def broken(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(crud, "create_symptom", broken)
    safe_client = TestClient(app, raise_server_exceptions=False)

    res = safe_client.post("/api/symptoms", json=VALID, headers={"Origin": "http://localhost:5173"})

    assert res.status_code == 500
    assert res.headers.get("access-control-allow-origin") == "http://localhost:5173"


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


# ---------------------------------------------------------------- trend

# "Now" for trend tests: 28 Nov 2026, 12:00 IST (06:30 UTC).
TREND_NOW = datetime(2026, 11, 28, 6, 30, tzinfo=timezone.utc)


@pytest.fixture
def trend_db(session_factory, monkeypatch):
    """Freeze the server clock at TREND_NOW and return a helper that inserts logs."""
    monkeypatch.setattr(crud, "utc_now", lambda: TREND_NOW)

    def add(severity, timestamp, patient_id="P-1001"):
        with session_factory() as db:
            db.add(SymptomLog(patient_id=patient_id, description="Fictional entry",
                              severity=severity, timestamp=timestamp))
            db.commit()

    return add


def trend(client, patient_id="P-1001", days=None):
    url = f"/api/patients/{patient_id}/trend"
    return client.get(url if days is None else f"{url}?days={days}")


def test_trend_calculates_correct_daily_average(client, trend_db):  # required test 16
    trend_db(2, datetime(2026, 11, 27, 4, 0, tzinfo=timezone.utc))
    trend_db(5, datetime(2026, 11, 27, 8, 0, tzinfo=timezone.utc))
    trend_db(6, datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc))
    trend_db(9, datetime(2026, 11, 28, 5, 0, tzinfo=timezone.utc))
    trend_db(1, datetime(2026, 11, 28, 5, 0, tzinfo=timezone.utc), patient_id="P-1002")

    res = trend(client)

    assert res.status_code == 200
    assert res.json() == [
        {"date": "2026-11-27", "average_severity": 4.33, "count": 3},  # (2+5+6)/3
        {"date": "2026-11-28", "average_severity": 9.0, "count": 1},
    ]


def test_trend_groups_by_ist_calendar_day(client, trend_db):
    # 19:00 UTC on the 20th is 00:30 IST on the 21st, so it belongs to the 21st.
    trend_db(8, datetime(2026, 11, 20, 19, 0, tzinfo=timezone.utc))
    # 18:00 UTC on the 20th is 23:30 IST on the 20th.
    trend_db(2, datetime(2026, 11, 20, 18, 0, tzinfo=timezone.utc))

    dates = {p["date"]: p["average_severity"] for p in trend(client).json()}

    assert dates == {"2026-11-20": 2.0, "2026-11-21": 8.0}


def test_trend_only_includes_last_30_days(client, trend_db):  # required test 17
    # Today is 28 Nov (IST), so the window is 30 Oct .. 28 Nov inclusive.
    trend_db(3, datetime(2026, 10, 29, 12, 0, tzinfo=timezone.utc))   # 29 Oct IST: excluded
    trend_db(4, datetime(2026, 10, 29, 18, 30, tzinfo=timezone.utc))  # 00:00 IST 30 Oct: included
    trend_db(7, datetime(2026, 11, 28, 6, 0, tzinfo=timezone.utc))    # today: included

    points = trend(client).json()

    assert [p["date"] for p in points] == ["2026-10-30", "2026-11-28"]


def test_trend_omits_days_without_entries(client, trend_db):
    trend_db(3, datetime(2026, 11, 20, 6, 0, tzinfo=timezone.utc))
    trend_db(6, datetime(2026, 11, 25, 6, 0, tzinfo=timezone.utc))

    points = trend(client).json()

    assert [p["date"] for p in points] == ["2026-11-20", "2026-11-25"]  # no zero-filled gaps


def test_trend_respects_days_parameter(client, trend_db):
    trend_db(3, datetime(2026, 11, 26, 6, 0, tzinfo=timezone.utc))
    trend_db(6, datetime(2026, 11, 28, 6, 0, tzinfo=timezone.utc))

    assert [p["date"] for p in trend(client, days=1).json()] == ["2026-11-28"]


def test_empty_trend_returns_empty_list(client, trend_db):  # required test 18
    res = trend(client, "P-9999")

    assert res.status_code == 200
    assert res.json() == []


@pytest.mark.parametrize("days", [0, -5, 366, "abc"])
def test_trend_rejects_invalid_days(client, days):
    assert trend(client, days=days).status_code == 422


# ---------------------------------------------------------------- safety nets

def test_default_database_lives_in_backend_folder():
    # Independent of the folder the server is started from.
    from pathlib import Path

    from app.database import DEFAULT_DB_PATH

    assert DEFAULT_DB_PATH == Path(__file__).resolve().parent.parent / "healthtrack.db"


def test_timezone_naive_timestamps_are_refused(session_factory):
    from sqlalchemy.exc import StatementError

    with session_factory() as db:
        db.add(SymptomLog(patient_id="P-1001", description="x", severity=5,
                          timestamp=datetime(2026, 11, 20, 9, 0)))  # no tzinfo
        with pytest.raises(StatementError, match="timezone-aware"):
            db.commit()


@pytest.mark.parametrize("bad_row", [
    {"severity": 0, "description": "x"},
    {"severity": 11, "description": "x"},
    {"severity": 5, "description": "   "},
])
def test_database_check_constraints_reject_invalid_rows(session_factory, bad_row):
    # Bypasses the API entirely: the database itself is the last line of defence.
    from sqlalchemy.exc import IntegrityError

    with session_factory() as db:
        db.add(SymptomLog(patient_id="P-1001", timestamp=datetime(2026, 11, 20, tzinfo=timezone.utc), **bad_row))
        with pytest.raises(IntegrityError, match="CHECK constraint failed"):
            db.commit()
