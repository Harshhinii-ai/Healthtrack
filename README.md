# HealthTrack: Patient Symptom Tracker

A web app where a patient logs symptoms over time and sees their history and a
30-day severity trend, so they can share it with their healthcare provider.

Built for the AidenAI AI/ML Intern build round. HealthTrack is a fictional
startup; **all patient data is fictional**. This is a demo, not a medical device:
it does not diagnose or give medical advice.

---

## Contents
1. [Problem and solution](#problem-and-solution)
2. [Features](#features)
3. [Tech stack](#tech-stack)
4. [Architecture](#architecture)
5. [Folder structure](#folder-structure)
6. [Setup and run](#setup-and-run)
7. [API documentation](#api-documentation)
8. [Database schema](#database-schema)
9. [Testing](#testing)
10. [Requirement traceability](#requirement-traceability)
11. [Key decisions and trade-offs](#key-decisions-and-trade-offs)
12. [Security notes and limitations](#security-notes-and-limitations)
13. [Future improvements](#future-improvements)
14. [AI usage](#ai-usage)
15. [Manual test checklist](#manual-test-checklist)

---

## Problem and solution

**Problem.** Patients forget how they felt last week. At an appointment they give
vague answers ("it's been bad on and off"), and the doctor has no data.

**Solution.** HealthTrack lets a patient record each symptom with a 1–10 severity
in a few seconds. The app keeps a timestamped history and shows the daily average
severity over the last 30 days, a simple trend the patient can show their doctor.

## Features

- **Log a symptom**: description plus a 1–10 severity (radio buttons, so invalid
  values are impossible). The **server** stamps the time.
- **Validated API**: empty or whitespace-only text, severity outside 1–10, and
  non-integers like `"5"`, `5.5` or `true` are rejected with clear messages.
  Invalid data is never saved.
- **History table**: one patient's entries, oldest first (newest at the bottom),
  with readable IST times and colour-coded severity.
- **30-day trend chart**: daily average severity, grouped by **IST calendar day**,
  with a fixed 1–10 scale. Days without entries are left out, never shown as 0.
- **Summary cards**: total logs, average severity (all time), latest severity.
- **Resilient UI**: loading states, "Try again" on failed loads, readable messages
  for network failures, timeouts and server errors, typed input kept on failure,
  and double-submit protection.
- **Accessible and responsive**: labelled inputs, keyboard-only use, visible focus
  outlines, WCAG AA contrast, single-column layout on phones.
- **Patient selector**: fictional patients `P-1001`, `P-1002`, `P-1003`, or any
  custom ID.

## Tech stack

| Layer | Technology | Why |
|---|---|---|
| Backend | **Python 3.11+, FastAPI** | Declarative validation, automatic Swagger docs, small and readable |
| Validation | **Pydantic v2** | Strict types (`StrictInt`), length and pattern rules in one place |
| Database access | **SQLAlchemy 2.x ORM** | No raw SQL strings (prevents SQL injection); easy to swap databases |
| Database | **SQLite** | Zero setup, a single file; enough for a prototype |
| Server | **Uvicorn** | Standard ASGI server for FastAPI |
| Frontend | **React + Vite** (JavaScript) | Component model, fast dev server |
| Chart | **Recharts** | Declarative React charts |
| Styling | Plain CSS | No UI library needed for this scope |
| Tests | **pytest** + FastAPI `TestClient` | Fast integration tests on a temporary database |

## Architecture

```mermaid
flowchart LR
    subgraph Browser["Browser: React (localhost:5173)"]
        UI["Components<br/>PatientSelector · SummaryCards<br/>SymptomForm · SeverityChart · SymptomTable"]
        APP["App.jsx<br/>state, loading, refresh"]
        API["services/api.js<br/>the only place that calls fetch()"]
        UI <--> APP --> API
    end

    subgraph Server["FastAPI (localhost:8000)"]
        MAIN["main.py<br/>CORS · 500 + 422 handlers"]
        ROUTER["routers/symptoms.py<br/>HTTP endpoints"]
        SCHEMAS["schemas.py<br/>validation rules"]
        CRUD["crud.py<br/>queries · IST trend"]
        MODELS["models.py<br/>SymptomLog table"]
        MAIN --> ROUTER
        ROUTER --> SCHEMAS
        ROUTER --> CRUD --> MODELS
    end

    DB[("SQLite<br/>backend/healthtrack.db")]

    API -- "HTTP + JSON" --> MAIN
    MODELS --> DB
```

**What happens when a patient clicks "Save entry":**
1. `SymptomForm` checks the input locally, disables the button and calls `App.handleSubmit`.
2. `api.js` sends `POST /api/symptoms` with JSON.
3. CORS lets the request through only from the frontend's origin.
4. Pydantic validates the body. Invalid data returns **422** and the route function never runs.
5. `crud.create_symptom` stamps the server's UTC time and saves the row through SQLAlchemy.
6. The API returns **201** with the saved record.
7. `App` reloads the history and trend, so the table, cards and chart update.
   On any failure the form shows "Not saved: …" and keeps what was typed.

## Folder structure

```
healthtrack/
├── backend/
│   ├── app/
│   │   ├── main.py            # app wiring: CORS, error handlers, startup
│   │   ├── errors.py          # turns validation errors into readable messages
│   │   ├── database.py        # engine, sessions, get_db
│   │   ├── models.py          # SymptomLog table + field limits
│   │   ├── schemas.py         # request/response models and validation rules
│   │   ├── crud.py            # create, list, 30-day IST trend; server clock
│   │   └── routers/
│   │       └── symptoms.py    # the three HTTP endpoints
│   ├── tests/
│   │   ├── conftest.py        # temporary database per test, fake clock
│   │   └── test_symptoms.py   # 48 tests
│   └── requirements.txt       # pinned versions
├── frontend/
│   ├── src/
│   │   ├── components/        # PatientSelector, SymptomForm, SymptomTable,
│   │   │                      # SeverityChart, SummaryCards
│   │   ├── services/api.js    # the only file that calls fetch()
│   │   ├── App.jsx            # page layout, shared state, data loading
│   │   ├── App.css            # all styles
│   │   └── main.jsx           # React entry point
│   └── package.json
├── LEARNING_GUIDE.md          # plain-English explanations of every part
└── README.md
```

## Setup and run

### Prerequisites
- **Python 3.11+** (developed and tested with 3.15.2)
- **Node.js 20.19+ or 22.12+** (required by Vite 8; tested with Node 26.13.1, npm 11.20.0)
- git

### 0. Get the code
```bash
git clone https://github.com/Harshhinii-ai/Healthtrack.git
cd Healthtrack
```
Run the commands below from this `Healthtrack` folder.

### 1. Backend (terminal 1)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
- API: http://localhost:8000
- Interactive API docs (Swagger): **http://localhost:8000/docs**
- The database file `backend/healthtrack.db` is created automatically on first start.

### 2. Frontend (terminal 2)
```bash
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173** (use `localhost`, not `127.0.0.1`: the API only
accepts requests from the exact origin `http://localhost:5173`).

### 3. Run the tests
```bash
cd backend
source .venv/bin/activate
pytest -v
```

### Production build of the frontend
```bash
cd frontend
npm run build          # output in frontend/dist
```

### Configuration (optional environment variables)
| Variable | Default | Purpose |
|---|---|---|
| `HEALTHTRACK_DATABASE_URL` | `sqlite:///<repo>/backend/healthtrack.db` | Database location |
| `HEALTHTRACK_FRONTEND_ORIGIN` | `http://localhost:5173` | The one origin CORS allows |
| `VITE_API_URL` (frontend) | `http://localhost:8000` | Where the frontend sends API requests |

## API documentation

Base URL: `http://localhost:8000`. All bodies are JSON. Every error response has
the shape `{"error": "<readable message>", ...}`.

### `POST /api/symptoms`: log a symptom

| Field | Type | Rules |
|---|---|---|
| `patient_id` | string | required; trimmed; 1–64 chars; letters, digits, `-`, `_` |
| `description` | string | required; trimmed; 1–500 chars (whitespace-only counts as empty) |
| `severity` | integer | required; **strict** integer 1–10 (`"5"`, `5.5`, `true` rejected) |

Any other field (e.g. `timestamp`) is rejected; the server sets the time.

```bash
curl -X POST http://localhost:8000/api/symptoms \
  -H "Content-Type: application/json" \
  -d '{"patient_id": "P-1001", "description": "Throbbing headache behind the eyes", "severity": 6}'
```
**201 Created**
```json
{
  "id": 1,
  "patient_id": "P-1001",
  "description": "Throbbing headache behind the eyes",
  "severity": 6,
  "timestamp": "2026-11-28T08:20:11.198626Z"
}
```
**422**: severity sent as a string, `"severity": "5"`
```json
{
  "error": "Severity must be a whole number from 1 to 10.",
  "details": [{ "field": "severity", "message": "Severity must be a whole number from 1 to 10." }]
}
```
**422**: whitespace-only description, `"description": "   "`
```json
{
  "error": "Description must not be empty.",
  "details": [{ "field": "description", "message": "Description must not be empty." }]
}
```

### `GET /api/patients/{patient_id}/symptoms`: history

Returns only that patient's logs, sorted by `timestamp` ascending, then `id`
ascending (deterministic tie-break). An unknown patient returns `[]` with **200**.

```bash
curl http://localhost:8000/api/patients/P-1001/symptoms
```
```json
[
  {
    "id": 1,
    "patient_id": "P-1001",
    "description": "Throbbing headache behind the eyes",
    "severity": 6,
    "timestamp": "2026-11-28T08:20:11.198626Z"
  },
  {
    "id": 2,
    "patient_id": "P-1001",
    "description": "Headache eased after rest",
    "severity": 3,
    "timestamp": "2026-11-28T08:20:11.224677Z"
  }
]
```

### `GET /api/patients/{patient_id}/trend?days=30`: daily average severity

- `days`: integer 1–365, default 30.
- Entries are grouped by **calendar date in Asia/Kolkata (IST, UTC+05:30)**,
  although timestamps are stored in UTC.
- The window is the last `days` IST calendar days **including today**.
- Days with no entries are **omitted** (never reported as 0). Sorted by date.

```bash
curl "http://localhost:8000/api/patients/P-1001/trend?days=30"
```
```json
[
  { "date": "2026-11-28", "average_severity": 4.5, "count": 2 }
]
```

### Status codes
| Code | When |
|---|---|
| 200 | Successful read (including empty lists) |
| 201 | Symptom created |
| 404 / 405 | Unknown URL / wrong HTTP method (`{"error": "Not Found"}`) |
| 422 | Validation failed; nothing saved |
| 500 | Unexpected server error; generic message only, details in the server log |

## Database schema

Table **`symptom_logs`** (SQLite):

| Column | Type | Constraints |
|---|---|---|
| `id` | INTEGER | primary key, auto-increment |
| `patient_id` | VARCHAR(64) | NOT NULL, **indexed** |
| `description` | VARCHAR(500) | NOT NULL, `CHECK (length(trim(description)) > 0)` |
| `severity` | INTEGER | NOT NULL, `CHECK (severity BETWEEN 1 AND 10)` |
| `timestamp` | DATETIME | NOT NULL, stored as **UTC**, set by the server |

The CHECK constraints are a second line of defence: even if API validation were
bypassed, the database refuses out-of-range severities and blank descriptions.

## Testing

### Automated backend tests: **48 passed**
```bash
cd backend && source .venv/bin/activate && pytest -v
# ======================== 48 passed, 1 warning in 0.32s =========================
```
- Each test uses a **fresh temporary SQLite database** (a `conftest.py` fixture
  overrides `get_db`), so tests never touch real data or each other.
- Time is controlled by replacing the server clock (`crud.utc_now`), with no `sleep()`.
- The 1 warning is a Starlette deprecation notice about the `httpx`-based test
  client. It does not affect results.
- **Proving the tests can fail:** temporarily replacing `StrictInt` with `int` made
  3 tests fail; grouping the trend by UTC instead of IST made 2 tests fail.

| # | Required test | Test function(s) in `backend/tests/test_symptoms.py` |
|---|---|---|
| 1 | Valid symptom created (201) | `test_valid_symptom_is_created` |
| 2 | Empty description rejected | `test_empty_description_is_rejected` |
| 3 | Whitespace-only description rejected | `test_whitespace_only_description_is_rejected` |
| 4 | Severity 0 rejected | `test_severity_zero_is_rejected` |
| 5 | Severity 11 rejected | `test_severity_eleven_is_rejected` |
| 6 | Wrong severity types (`"5"`, `5.5`, `true`) | `test_wrong_severity_types_are_rejected` (3 cases) |
| 7 | Missing fields rejected | `test_missing_fields_are_rejected` (3 cases) |
| 8 | Empty patient_id rejected | `test_empty_patient_id_is_rejected` (2 cases) |
| 9 | 5 logs with unique timestamps | `test_five_logs_stored_and_retrieved_with_unique_timestamps` |
| 10 | History filtered by patient | `test_history_is_filtered_by_patient` |
| 11 | Other patients excluded | `test_other_patients_records_are_excluded` |
| 12 | Ascending timestamp order | `test_history_is_in_ascending_timestamp_order` (includes tie-break) |
| 13 | Empty history returns `[]` | `test_empty_history_returns_empty_list` |
| 14 | Rejected entries not persisted | `test_rejected_entries_are_not_persisted` |
| 15 | Persistence across DB sessions | `test_data_persists_across_new_database_sessions` |
| 16 | Correct daily average | `test_trend_calculates_correct_daily_average` |
| 17 | 30-day window filter | `test_trend_only_includes_last_30_days` |
| 18 | Empty trend handled | `test_empty_trend_returns_empty_list` |

Additional tests cover: IST midnight grouping, omitted empty days, the `days`
parameter and invalid values, severity boundaries 1 and 10, client-sent timestamps
rejected, 501-character descriptions, malformed or missing JSON, non-text fields,
malformed patient IDs in the URL, the generic 500 message, CORS headers on 500
responses, CORS origin restriction, 404 error shape, the database path, and
refusal of timezone-naive timestamps, and the database CHECK constraints
(inserting invalid rows directly, bypassing the API).

### Frontend testing
- `npm run lint` (oxlint): clean. `npm run build`: succeeds.
- During development, ad hoc **headless-Chrome scripts** (not committed) exercised
  the real app against a throwaway database: integration 11/11, chart and cards
  11/11, edge cases 17/17 (backend down + retry, slow network + double click, long
  and HTML-looking text, real 500), keyboard-only 7/7.
- **[Manual test checklist](#manual-test-checklist)** (end of this README): completed by hand
  on 28 Nov 2026, 22 of 23 passed, 1 skipped, 0 failed.

### Fresh-clone check
The repository was cloned into an empty folder and set up using only the commands
above: 48 tests passed, `npm ci`, lint and build succeeded, `npm audit` reported 0
vulnerabilities.

## Requirement traceability

| Requirement | Where | How verified | Status |
|---|---|---|---|
| **MUST 1**: data model (patient ID, description, severity 1–10, timestamp) | `backend/app/models.py` | Tests 9, 15; `test_database_check_constraints_reject_invalid_rows` | ✅ Done |
| **MUST 2**: submit API with validation | `schemas.py`, `routers/symptoms.py`, `errors.py` | Tests 1–8, 14; curl examples above | ✅ Done |
| **MUST 3**: history sorted by timestamp | `crud.list_symptoms`, `routers/symptoms.py` | Tests 9–13 | ✅ Done |
| **SHOULD 4**: frontend form and table (newest at bottom) | `frontend/src/components/*`, `App.jsx` | Browser integration suite 11/11; manual checklist (all passed) | ✅ Done |
| **SHOULD 5**: frontend error handling | `services/api.js`, `SymptomForm.jsx`, `SymptomTable.jsx`, `SeverityChart.jsx` | Browser edge-case suite 17/17; manual checklist (all passed, #16 automated only) | ✅ Done |
| **COULD 6**: 30-day severity trend chart | `crud.get_trend`, `SeverityChart.jsx` | Tests 16–18 + IST tests; browser chart suite 11/11 | ✅ Done |
| Deliverable: README (setup, decisions, AI usage) | this file | n/a | ✅ Done |
| Deliverable: narrated demo video | n/a | n/a | ⏳ To be recorded |

## Key decisions and trade-offs

| Decision | Why | Trade-off |
|---|---|---|
| **Server sets the timestamp**; client timestamps are rejected | One trusted clock; entries can't be back-dated | A patient can't log something that happened earlier |
| **Store UTC, group and display in IST** | UTC is unambiguous; patients think in local calendar days. An entry at 00:30 IST belongs to that IST day, even though it's the previous day in UTC | IST is hard-coded (fixed UTC+05:30, no daylight saving); other time zones would need a per-user setting |
| **Strict integer severity** | `"5"` or `true` usually means a client bug; silently converting hides it | Clients must send real JSON numbers |
| **Validation in Pydantic and DB CHECK constraints** | Friendly messages at the API, safety net in the database | Rules live in two places (kept in sync via shared constants) |
| **Sort by `timestamp, id`** | Deterministic order when timestamps tie | None meaningful |
| **Trend grouped in Python** | SQLite lacks timezone support; Python makes the IST rule readable and testable | Fine for a 30-day window per patient; a large dataset would use database-side aggregation |
| **Omit days without entries** | "Not logged" ≠ severity 0; a 0 would mislead a doctor | Gaps appear as gaps on the chart (intended) |
| **Fixed 1–10 y-axis, full 30-day x-axis, straight lines** | Changes shown in proportion; gaps in time visible; no invented in-between values | Less "zoomed in" detail |
| **Summary cards computed in the browser** | Data is already loaded; always matches the table | Would need an API endpoint with pagination for very long histories |
| **SQLite** | Zero setup for a prototype | Not for concurrent production load; SQLAlchemy makes moving to PostgreSQL mostly a URL change |
| **`api.js` as the only network layer** | One place for URLs, timeouts and error messages | None meaningful |
| **Severity as radio buttons, no default** | Invalid values impossible; forces a conscious choice | One extra click |

## Security notes and limitations

**What is protected**
- **SQL injection:** only the SQLAlchemy ORM is used; values are never concatenated into SQL.
- **Script injection (XSS):** React renders user text as text; `dangerouslySetInnerHTML` is never used. Tested with `<img src=x onerror=…>`.
- **Input validation:** strict types, length limits, a patient-ID pattern, unknown fields rejected, plus database CHECK constraints.
- **No internal details leak:** unexpected errors return a generic 500 message; the real error goes only to the server log.
- **CORS** allows only the frontend origin, with only GET and POST.
- **No secrets** in the repository (`.env`, `*.db`, `.venv`, `node_modules` are git-ignored).

**Important limitations: this is a demo, not production software**
- **Filtering by `patient_id` is NOT authentication or authorization.** Anyone who
  knows or guesses a patient ID can read and add to that patient's records.
- **CORS is not access control**: it only restricts browsers; tools like `curl` can call the API directly.
- Patient IDs appear in URLs and therefore in server access logs.
- No encryption at rest (plain SQLite file) or in transit (HTTP in development).
- No rate limiting, no audit log, no server-side duplicate detection.
- HealthTrack is **not HIPAA-compliant** and makes no compliance claims.

**A production version would need:** user authentication, per-patient
authorization (a patient sees only their own data; a provider only their
patients'), HTTPS, encryption at rest, audit logs of every read and write, rate
limiting, data-retention rules, consent and privacy safeguards, and a managed
database such as PostgreSQL.

## Future improvements
- Authentication and role-based access (patient, provider).
- Edit and delete entries (with an audit trail).
- Let patients record when a symptom happened, within limits and validated server-side.
- Per-user time zone instead of fixed IST.
- Pagination for long histories; server-side aggregation for large datasets.
- Symptom categories or tags, and filtering by them.
- Export (PDF or CSV) to share with a provider.
- Automated frontend tests (e.g. Vitest + Testing Library, Playwright) in CI.
- Database migrations (Alembic) instead of `create_all`.

## AI usage

**Tool:** Claude Code (Anthropic, model Claude Opus 5.5), used in VS Code
throughout the build. I gave it a written brief (kept locally, not in this repo)
covering the requirements, the fixed tech stack, the project structure, coding
rules, honesty rules (never fabricate results; mark anything unverified) and a
phase-by-phase plan in which it explained each step to me before moving on.

**What the AI did, by phase**

| Phase | AI-generated / AI-assisted work |
|---|---|
| Environment and setup | Checked tool versions; created the folder structure, virtual environment, pinned `requirements.txt`, Vite React app, `.gitignore` |
| Data model | `database.py`, `models.py` (CHECK constraints, UTC handling) |
| API | `schemas.py`, `crud.py`, `routers/symptoms.py`, `main.py`, `errors.py` |
| Tests | `conftest.py`, `test_symptoms.py` (48 tests), deliberate-break checks |
| Frontend | All components, `App.jsx`, `api.js`, `App.css` |
| Trend | IST grouping in `crud.get_trend`, `SeverityChart.jsx`, `SummaryCards.jsx` |
| Verification | Ran tests, lint, builds, ad hoc headless-Chrome scripts, contrast calculations, a fresh-clone check |
| Review | Code review and refactors; security notes |
| Docs | This README and `LEARNING_GUIDE.md` |

**Decisions the AI suggested** (all reviewed in the learning guide): rejecting
client-sent timestamps (`extra="forbid"`), strict integer severity, the
`timestamp, id` tie-break, IST grouping with a fixed offset, omitting empty days,
a fixed chart axis, radio buttons for severity, a 10-second request timeout,
ignoring stale responses on patient change, `useRef` double-submit protection,
and an absolute database path.

**Bugs found during AI-assisted verification and fixed**
- 500 errors appeared as "Can't reach the server" (missing CORS header on error responses).
- A rapid double click saved two entries.
- A 500-character word pushed the Severity column out of view.
- Input borders failed WCAG contrast (1.81:1 → 3.55:1).
- The database path depended on the folder the server was started from.
- GET requests triggered unnecessary CORS preflights (4 → 2 requests per page load).

**What I reviewed, tested and changed myself**

- Installed Python 3.15 and Node.js myself and confirmed the versions.
- Ran the backend (`uvicorn`) and frontend (`npm run dev`) myself in VS Code
  terminals, including stopping and restarting the backend for the failure tests.
- Worked through the [manual test checklist](#manual-test-checklist) by hand in
  Chrome on 28 Nov 2026: **22 of 23 checks passed, 1 skipped** (#16, which needs a
  deliberately broken database and is covered by an automated check), **0 failed**.
  This included validation messages, saving and ordering, persistence after
  refresh, per-patient separation, custom patient IDs, the chart and tooltip,
  server-down handling and retry, double-click protection, long text, HTML-looking
  text, keyboard-only use (including changing patient with the keyboard, which
  could not be automated on macOS), phone-width layout and the disclaimers.
- Decided to keep my local AI-assistant instruction file out of the public repository.

**Still unverified**
- Screen-reader use (e.g. VoiceOver) has not been tested.
- Browsers other than Chrome on macOS have not been tested by hand.

## Manual test checklist

Run the backend and frontend (see [Setup and run](#setup-and-run)), open
**http://localhost:5173**, and work through each row. All data is fictional.

"Automated" shows what a headless-Chrome script verified during development
(scripts were run ad hoc and are not part of this repo). "Manual" shows what I
checked by hand in Chrome on macOS on 28 Nov 2026: **22 of 23 passed, 1 skipped,
0 failed**.

| # | Area | Steps | Expected result | Automated | Manual |
|---|---|---|---|---|---|
| 1 | Load | Open the app on a patient with no data (e.g. P-1003) | "No symptoms logged yet…", empty chart message, cards show 0 / – / – | ✅ | ✅ 28 Nov 2026 |
| 2 | Validation | Click **Save entry** with an empty description | "Please describe the symptom." Nothing saved | ✅ | ✅ 28 Nov 2026 |
| 3 | Validation | Type only spaces, click Save | Same message as #2 | ☐ (backend test only) | ✅ 28 Nov 2026 |
| 4 | Validation | Type a description, don't pick a severity, click Save | "Please choose a severity from 1 to 10." | ✅ | ✅ 28 Nov 2026 |
| 5 | Submit | Description + severity 4, click Save | "Symptom saved.", form clears, row appears **at the bottom**, cards and chart update | ✅ | ✅ 28 Nov 2026 |
| 6 | Order | Add a second entry | Newest entry is the last row | ✅ | ✅ 28 Nov 2026 |
| 7 | Persistence | Refresh the page | All entries still shown | ✅ | ✅ 28 Nov 2026 |
| 8 | Patients | Switch to P-1002, then back to P-1001 | Each patient sees only their own entries | ✅ | ✅ 28 Nov 2026 |
| 9 | Custom ID | Choose "Other patient ID…", enter `P 2001` (with a space) | "Use 1–64 letters, numbers, hyphens or underscores." | ☐ | ✅ 28 Nov 2026 |
| 10 | Custom ID | Enter `P-2001`, click Load patient | Empty history for P-2001; entries save to P-2001 | ☐ | ✅ 28 Nov 2026 |
| 11 | Chart | Log entries on one day only | One dot + "Only one day logged so far…" | ✅ | ✅ 28 Nov 2026 |
| 12 | Chart | Hover a dot | Tooltip with date, average and number of entries | ☐ | ✅ 28 Nov 2026 |
| 13 | Network failure | Stop the backend (Ctrl+C), then save | "Not saved: Can't reach the server…", typed text kept, button usable | ✅ | ✅ 28 Nov 2026 |
| 14 | Load failure | With the backend stopped, refresh the page | History **and** chart show an error with **Try again** | ✅ | ✅ 28 Nov 2026 |
| 15 | Retry | Start the backend, click **Try again** | Data loads, errors disappear | ✅ | ✅ 28 Nov 2026 |
| 16 | Server error | (Dev only) make the DB read-only and save | "Not saved: The server ran into a problem…", no technical details shown | ✅ | — skipped (needs a deliberately broken DB; covered by the automated check) |
| 17 | Double submit | Double-click **Save entry** quickly | Exactly one new entry; button shows "Saving…" while busy | ✅ | ✅ 28 Nov 2026 |
| 18 | Long text | Paste a 500-character word | Wraps inside the Symptom column; Severity column stays visible | ✅ | ✅ 28 Nov 2026 |
| 19 | Injection | Save `<b>hello</b>` | Shown literally as text, not bold | ✅ | ✅ 28 Nov 2026 |
| 20 | Keyboard | Use only Tab / Space / arrow keys / Enter to log an entry | Every control reachable with a visible focus outline; arrows change severity; Enter saves | ✅ | ✅ 28 Nov 2026 |
| 21 | Keyboard | Focus the patient selector and change patient with the keyboard | Native menu opens; selecting a patient loads their data | ☐ (not automatable headless on macOS) | ✅ 28 Nov 2026 |
| 22 | Mobile | Narrow the window to phone width (~375px) | Single column, no sideways scrolling, table readable | ✅ | ✅ 28 Nov 2026 |
| 23 | Disclaimer | Look at the chart and footer | "Not a diagnosis" note and footer disclaimer visible | ✅ | ✅ 28 Nov 2026 |
