# HealthTrack Learning Guide

My notes on how the project works, written so I can explain it in my own words.
Each section ends with likely interview questions.

**Contents:**
[1. Big picture](#1-the-big-picture) ·
[2. Tools](#2-tools-phase-2) ·
[3. Setup](#3-project-setup-phase-3) ·
[4. Database](#4-database-and-data-model-phase-4) ·
[5. API](#5-validation-and-api-endpoints-phase-5) ·
[6. Tests](#6-automated-tests-phase-6) ·
[7. React](#7-react-frontend-phase-7) ·
[8. Integration](#8-connecting-frontend-and-backend-phase-8) ·
[9. Trend](#9-trend-chart-and-summary-cards-phase-9) ·
[10. Edge cases](#10-error-handling-and-edge-cases-phase-10) ·
[11. Verification](#11-final-verification-phase-11) ·
[12. Review](#12-architecture-security-and-code-quality-review-phase-12) ·
[13. Git & GitHub](#13-git-and-github-phase-13)

## 1. The big picture

HealthTrack has two halves that talk to each other:

| Part | Analogy | Technology | Runs where |
|---|---|---|---|
| **Frontend** | The restaurant dining room: what the customer sees | React (JavaScript) | In the patient's browser |
| **Backend** | The kitchen: checks orders, cooks, stores food | FastAPI (Python) | On a server (my laptop during development) |
| **Database** | The pantry: where things are stored | SQLite (a single file) | Next to the backend |

- **Client / server:** the browser is the *client* (it asks for things); the backend
  is the *server* (it answers). Like a customer (client) and a waiter (server).

## 2. Tools (Phase 2)

- **Python** runs the backend.
- **Node.js** runs JavaScript outside the browser. We only need it while developing,
  to run the tools that build the React frontend.
- **pip** is Python's "app store" for libraries. **npm** is the JavaScript one.
- **Library / package:** ready-made code someone else wrote (e.g. FastAPI), so we
  don't rebuild common things from scratch.

## 3. Project setup (Phase 3)

```
healthtrack/
├── backend/        ← Python API (the kitchen)
│   ├── app/        ← our application code
│   ├── tests/      ← automated tests
│   ├── .venv/      ← private Python libraries for this project (not committed)
│   └── requirements.txt
└── frontend/       ← React app (the dining room)
    ├── src/        ← our React code
    └── package.json
```

- **Virtual environment (`.venv`)**: a private box of Python libraries just for this
  project, so it doesn't clash with other projects on my laptop. Like a separate
  pencil case per subject.
- **`requirements.txt`**: the shopping list of Python libraries, with **exact
  versions pinned** (e.g. `fastapi==0.165.0`) so anyone installs exactly what I
  tested with.
- **`package.json`**: the frontend's shopping list. `npm install` reads it.
- **Vite**: a tool that runs the React app during development (`npm run dev`) and
  bundles it into plain files for the browser (`npm run build`).
- **Git**: a save-point system for code. Each **commit** is a labelled snapshot I
  can go back to. **`.gitignore`** lists files git must never save, like
  `.venv`, `node_modules` (huge, re-downloadable) and `*.db` (patient data).

## Interview Q&A

**Q: Why separate frontend and backend folders?**
A: They're different programs in different languages with different jobs. Keeping
them apart makes each easier to understand, test and run.

**Q: Why pin exact versions in requirements.txt?**
A: So the project installs the same way on the reviewer's machine as on mine. A
newer library version could change behaviour and break things.

**Q: Why is `*.db` in .gitignore?**
A: The database holds patient data. Even though ours is fictional, real health data
must never be committed to a public repository. It's a good habit from day one.

## 4. Database and data model (Phase 4)

**Files:** `backend/app/database.py`, `backend/app/models.py`

### Key terms
- **SQLite:** a whole database stored in one file (`healthtrack.db`). No separate
  database server to install, so it's perfect for a prototype.
- **Table:** like a spreadsheet. Each **row** is one symptom entry; each **column**
  is one piece of information (patient, description, severity, time).
- **Primary key (`id`):** a unique number for each row, like a receipt number.
  The database assigns it automatically: 1, 2, 3…
- **ORM (Object-Relational Mapper), SQLAlchemy:** lets me work with rows as Python
  objects (`SymptomLog(severity=5)`) instead of writing SQL text by hand. A
  translator between Python and the database. Because SQLAlchemy sends values
  separately from the query, user input can't be run as SQL. This prevents
  **SQL injection**.
- **Session:** a conversation with the database. I add/read objects, then
  `commit()` saves everything at once (like pressing "Save"). If something fails,
  nothing half-saved is left behind.
- **Index (on `patient_id`):** like the index at the back of a book. The database
  can jump straight to one patient's rows instead of reading every row.
- **CHECK constraint:** a rule the database itself enforces. Even if a bug skipped
  the API's validation, SQLite would still refuse severity 11 or a blank description.
  This is "defence in depth": two locks on the same door.

### The table: `symptom_logs`

| Column | Type | Rule |
|---|---|---|
| `id` | integer | primary key, auto-assigned |
| `patient_id` | text (max 64) | required, indexed |
| `description` | text (max 500) | required, can't be blank (CHECK) |
| `severity` | integer | required, 1–10 (CHECK) |
| `timestamp` | datetime (UTC) | set by the server |

### Decisions I can explain
- **The server sets the timestamp, not the patient.** The patient can't accidentally
  (or deliberately) back-date or future-date an entry, and every entry uses the
  same clock.
- **Times are stored in UTC.** UTC is the world's "reference clock" with no daylight
  saving. Storing one standard avoids confusion; we convert to IST only when
  displaying or grouping by day.
- **`UTCDateTime` helper:** SQLite forgets timezones. Without this helper a time
  would come back without the "+00:00" label, and the browser would wrongly treat
  it as local time (off by 5½ hours in India).
- **`utc_now()` function:** the single place the server reads the clock, so tests can
  pretend it's a different time instead of waiting.
- **`get_db()`:** gives each web request its own session and always closes it,
  even if the request crashes. Like borrowing a library book and always returning it.

### How it was verified
A script saved 5 fictional entries for `P-1001`. A **separate** Python process
(simulating a backend restart) read back all 5 with 5 unique timestamps. Inserting
severity 11 and a whitespace-only description directly into the database was
rejected by the CHECK constraints.

### Interview Q&A
**Q: Why SQLite instead of PostgreSQL?** No server to set up and one file to manage,
which suits a 3-hour prototype. Because I use SQLAlchemy, switching to PostgreSQL
later is mostly changing the connection URL.

**Q: Why validate in both the API and the database?** The API gives friendly error
messages; the database is the last line of defence if a bug or another tool skips
the API.

**Q: Why index patient_id?** Every main query filters by patient. The index makes
those lookups fast as the table grows.

## 5. Validation and API endpoints (Phase 5)

**Files:** `schemas.py` (rules), `crud.py` (database work), `routers/symptoms.py`
(URLs), `main.py` (app setup, error handling, CORS)

### Key terms
- **API:** the menu of things the backend can do, and how to ask for them.
- **HTTP:** the language browsers and servers use to talk. Every request has a
  **method** (what to do) and a **URL** (what to do it to).
- **GET / POST:** GET = "give me data" (reading the history). POST = "here is new
  data, save it" (logging a symptom).
- **REST:** a convention for designing URLs around *things*:
  `/api/patients/P-1001/symptoms` reads naturally as "patient P-1001's symptoms".
- **JSON:** the text format the data travels in, e.g.
  `{"patient_id": "P-1001", "description": "Headache", "severity": 5}`.
- **Status codes:** a 3-digit result number. **200** OK · **201** created ·
  **422** your data broke a rule · **500** the server broke.
- **FastAPI:** the Python framework that turns my functions into web URLs and
  auto-generates the Swagger test page at `/docs`.
- **Pydantic:** checks incoming data against rules *before* my code sees it, like a
  bouncer checking IDs at the door.
- **CRUD:** Create, Read, Update, Delete, the four basic database jobs. We use
  Create (`create_symptom`) and Read (`list_symptoms`).
- **CORS:** a browser safety rule. A page from `localhost:5173` may only call an API
  on `localhost:8000` if the API says "I trust that address". We trust only our
  own frontend.

### What happens when a patient submits a symptom
1. The browser sends `POST /api/symptoms` with JSON.
2. FastAPI hands the JSON to Pydantic (`SymptomCreate`).
3. Pydantic strips spaces, then checks every rule. **If any rule fails**, my
   error handler turns Pydantic's technical message into a friendly one and returns
   **422**. My function never runs, so nothing is saved.
4. If valid, the router calls `crud.create_symptom`, which adds the row and commits.
5. The database fills in `id`; the server's clock fills in `timestamp`.
6. The API returns **201** with the saved record.

### The rules and why
| Rule | How | Why |
|---|---|---|
| Trim spaces | `str_strip_whitespace=True` | `"   "` must count as empty |
| Description not empty, ≤ 500 chars | `min_length=1, max_length=500` | Required; stops huge inputs |
| Severity 1–10 | `ge=1, le=10` | The scale the app uses |
| Severity must be a real integer | `StrictInt` | Normally Pydantic turns `"5"` into `5` and `true` into `1`, which hides client bugs |
| Patient ID: letters, numbers, `-`, `_` | `pattern=` | Safe to put in a URL; blocks odd input |
| No extra fields | `extra="forbid"` | A client can't sneak in its own `timestamp` |

### Sorting history: why `timestamp ASC, id ASC`?
Two entries can have the exact same timestamp. Sorting by timestamp alone would
leave their order up to the database, which could differ between requests. Adding
`id` as a **tie-breaker** makes the order the same every time (**deterministic**).

### Errors never leak internals
The 500 handler logs the real error on the server but sends the client only
"Something went wrong on our side." Stack traces can reveal file paths, SQL and
library versions, which are useful to an attacker.

### How it was verified (real results)
With the live server on a throwaway database: a valid entry returned 201 with the
description trimmed. Empty, whitespace-only, severity 0/11/"5"/5.5/true, blank
patient ID, missing fields, an extra `timestamp`, broken JSON and a JSON array all
returned 422 with a readable message, and only the 1 valid row was in the
database. History came back oldest-first with the tie-break working, filtered to
one patient, and `[]` with 200 for an unknown patient. CORS allowed
`localhost:5173` and refused another origin.

### Interview Q&A
**Q: Why 422 and not 400?** 422 means "I understood your request, but the data
breaks a rule". That's exactly a validation failure. It's also FastAPI's standard.

**Q: How do you guarantee invalid data is never saved?** Validation runs before my
route function, so invalid data never reaches the database code. As a backup, the
database's CHECK constraints refuse bad severities and blank descriptions.

**Q: Why return [] instead of 404 for a patient with no logs?** "No entries yet" is
a normal state, not an error. The frontend can just show "No symptoms logged yet."

**Q: Is filtering by patient_id secure?** No. It isn't authentication. Anyone who
knows an ID could read that patient's logs. A real product needs login and checks
that the user may see that patient's data.

## 6. Automated tests (Phase 6)

**Files:** `backend/tests/conftest.py` (setup), `backend/tests/test_symptoms.py` (tests)
**Run:** `cd backend && source .venv/bin/activate && pytest -v`

### Key terms
- **Automated test:** a small program that uses my app and checks the answer, e.g.
  "send severity 11 → expect 422". It re-checks everything in under a second, every
  time I change code.
- **pytest:** the Python tool that finds functions named `test_...` and runs them.
- **assert:** "this must be true, otherwise fail the test".
- **Fixture:** reusable setup that pytest hands to a test automatically, e.g. a
  fresh `client` connected to an empty database. Defined in `conftest.py`.
- **TestClient:** a pretend browser that sends requests to the app without starting
  a real server.
- **Dependency override:** the app normally gets its database from `get_db()`. In
  tests I swap that for a version that uses a **temporary database file**, so tests
  never touch real data and each test starts empty.
- **Monkeypatch:** temporarily replace a function during one test. I replace the
  server clock (`crud.utc_now`) so time moves exactly one hour per entry, with no
  `sleep()` and no flaky timing.
- **Parametrize:** run the same test with several inputs, e.g. severity `"5"`,
  `5.5` and `true`, each reported separately.
- **Unit vs integration test:** a unit test checks one small piece alone; an
  integration test checks pieces working together. Most of mine are integration
  tests: request → validation → database → response.

### What is tested (28 test cases, all passing)
Required 1–15: valid create (201), empty / whitespace description, severity 0 and
11, wrong types (`"5"`, `5.5`, `true`), each missing field, empty patient ID, 5 logs
with unique timestamps, filtering by patient, excluding other patients, ascending
order (with a same-timestamp tie-break), empty history `[]`, rejected entries not
saved, persistence across a fresh database connection.
Extra: severity boundaries 1 and 10 accepted, client-sent timestamp rejected,
501-character description rejected, broken JSON, malformed patient ID in the URL,
generic 500 message that leaks no internals, and CORS allowing only the frontend.

Required tests 16–18 (trend) are added with the trend endpoint in Phase 9.

### Proving the tests actually work
A test that can never fail is useless. I temporarily changed `StrictInt` to a
plain `int`: 3 tests failed (`"5"` and `true` were accepted and saved). Changing it
back made all tests pass again.

### Interview Q&A
**Q: Why a separate test database?** Tests create and check data. Using the real
database would mix test rows with real ones, and leftovers from one test could
break another. A fresh temporary file per test makes every test independent.

**Q: How do you test timestamps without waiting?** I replace the server's clock with
a fake one that I move forward by hand. Tests are fast and always give the same result.

**Q: How do you know your tests aren't just passing by accident?** I broke the
strict-integer rule on purpose and watched the right tests fail.

## 7. React frontend (Phase 7)

**Files:** `frontend/src/App.jsx`, `App.css`, `components/PatientSelector.jsx`,
`components/SymptomForm.jsx`, `components/SymptomTable.jsx`

### Key terms
- **React:** a JavaScript library for building screens out of reusable pieces.
- **Component:** one piece of the screen, written as a function that returns what
  to show (JSX). Like LEGO bricks: `PatientSelector`, `SymptomForm` and
  `SymptomTable` are bricks; `App` snaps them together.
- **JSX:** HTML-like code inside JavaScript, e.g. `<h1>HealthTrack</h1>`. React
  turns it into real page elements. Text in JSX is automatically **escaped**, so a
  description like `<script>` is shown as text, never run. That's why we never use
  `dangerouslySetInnerHTML`.
- **Props:** inputs passed *into* a component from its parent, like arguments to
  a function. `<SymptomTable logs={logs} />` hands the table the list to show.
- **State (`useState`):** a component's memory. When state changes, React redraws
  the parts of the screen that use it. E.g. `const [severity, setSeverity] =
  useState(null)`: `severity` is the current value, `setSeverity` changes it.
- **Controlled input:** an input whose value comes from state (`value={description}`)
  and updates state on every keystroke (`onChange`). React is always the single
  source of truth for what's typed.
- **Event handler:** a function that runs when the user does something, e.g.
  `onSubmit={handleSubmit}`. `event.preventDefault()` stops the browser's default
  behaviour of reloading the page on form submit.

### How the pieces connect
```
App  (state: patientId, logs)
├── PatientSelector  ← props: patientId, onChange   → tells App which patient
├── SymptomForm      ← props: onSubmit              → hands App a new entry
└── SymptomTable     ← props: logs                  → just displays
```
Data flows **down** through props; events flow **up** through callback functions
(`onChange`, `onSubmit`). Only `App` owns the shared data.

### Decisions I can explain
- **Severity as 10 radio buttons**, not a free text box: the user *can't* type an
  invalid value like 15 or "abc", and radio buttons work with the keyboard (Tab to
  the group, arrow keys to choose) and screen readers. It's wrapped in a
  `<fieldset>` with a `<legend>` so screen readers announce "Severity".
- **No default severity** (starts empty): forces a conscious choice instead of
  silently logging a 5.
- **Form only clears on success:** if saving fails, the patient's typed text stays.
- **Button disabled while saving** (`submitting` state): prevents double-clicks
  creating duplicate entries.
- **Times shown in IST** with the column header saying so, matching how the trend
  chart groups days.
- **Accessibility:** every input has a `<label>`; a visible blue focus outline for
  keyboard users; errors use `role="alert"` so screen readers announce them; colour
  contrast meets WCAG AA (e.g. muted text #4a5a63 on white ≈ 7:1).
- **Medical disclaimer** in the footer: the app tracks, it does not diagnose.

### Interview Q&A
**Q: What's the difference between props and state?** Props are given to a
component by its parent (read-only for the child). State is the component's own
memory that it can change. Changing either makes React redraw.

**Q: Why is the patient list in App and not in SymptomTable?** Both the form (adds
entries) and the table (shows them) need it. Shared data lives in the closest
common parent. This is called "lifting state up".

**Q: How do you prevent XSS (script injection) in the table?** React escapes text
in JSX automatically, so user text is displayed, never executed.

## 8. Connecting frontend and backend (Phase 8)

**Files:** `frontend/src/services/api.js` (new), `App.jsx`, `SymptomForm.jsx`,
`SymptomTable.jsx`

### Key terms
- **fetch:** the browser's built-in function for sending an HTTP request, e.g.
  `fetch('http://localhost:8000/api/symptoms', { method: 'POST', body: ... })`.
- **Asynchronous (async) code:** a request takes time. Instead of freezing the page
  while waiting, JavaScript carries on and comes back when the answer arrives. Like
  ordering food and getting a buzzer: you don't stand at the counter.
- **Promise:** that buzzer. An object that will later hold either the result or an
  error.
- **`async` / `await`:** a readable way to wait for a Promise: `const data = await
  getSymptoms(id)` means "pause this function here until the data arrives".
- **try / catch:** "try this; if it throws an error, run the catch block instead
  of crashing". Used in the form to show "Not saved: …".
- **`useEffect`:** tells React "after drawing the screen, also do this side job",
  here loading the history. The list at the end, `[patientId, refreshKey]`, says
  *when* to rerun it: whenever the patient changes or we ask for a refresh.

### Why one `api.js` file?
Components never call `fetch` themselves. They call `getSymptoms()` and
`createSymptom()`. All the network details (URL, headers, timeout, turning failures
into friendly messages) live in one place. If the API address changes, I edit one
line.

### What happens when the patient clicks "Save entry"
1. `SymptomForm` checks the input locally (description, severity chosen).
2. It disables the button, then `await`s `onSubmit(...)`, which is `App.handleSubmit`.
3. `App` calls `createSymptom()` in `api.js`, which sends `POST /api/symptoms`.
4. The backend validates, saves, and returns **201**.
5. `App` calls `reloadHistory()`, which bumps `refreshKey`, so the `useEffect` reruns
   and fetches the updated list, and the new entry appears at the bottom.
6. The form clears and shows "Symptom saved."
7. **If any step fails**, `api.js` throws an `ApiError` with a readable message, the
   form's `catch` shows "Not saved: …", and the typed text is **kept**.

### How `api.js` turns failures into messages
| What went wrong | How we detect it | Message |
|---|---|---|
| Server down / no internet / CORS | `fetch` itself throws | "Can't reach the server…" |
| No answer within 10 s | `AbortSignal.timeout` fires | "The server took too long…" |
| Server crashed (5xx) | `response.status >= 500` | "The server ran into a problem…" (no internals) |
| Validation error (422) | `!response.ok` | the backend's own friendly `error` text |

### Two subtle bugs I prevented
- **Race condition when switching patients quickly:** if P-1001's request is slow
  and I switch to P-1002, the old answer could arrive *last* and show P-1001's data
  under P-1002. The `ignore` flag in the effect's **cleanup function** discards
  answers for a patient who is no longer selected.
- **Typed text under the wrong patient:** `<SymptomForm key={patientId} />` gives
  the form a fresh start when the patient changes, so half-typed text for one
  patient can't be saved to another.

### CORS in practice
The frontend runs on `http://localhost:5173` and the API on `http://localhost:8000`.
Different ports count as different "origins", so the browser asks the API for
permission first. The API only allows `http://localhost:5173`. (Opening the app via
`127.0.0.1:5173` instead would be blocked, because that's a different origin.)

### How it was verified (real results)
An automated browser script (headless Chrome) ran against the real backend on a
throwaway database. All 11 checks passed: empty-history message, empty description
and missing severity blocked, save + auto-refresh, form cleared, newest at the
bottom, entries survive a page refresh, switching patient shows only that
patient's data, and with the backend stopped: a readable network error, typed
text kept, and the Save button re-enabled.

### Interview Q&A
**Q: Why does the table reload from the server after saving, instead of just adding
the entry locally?** The server is the source of truth. Reloading shows exactly what
was stored, including the server's id and timestamp, and confirms it really saved.

**Q: What is `useEffect` for here?** Loading data from the backend is a "side effect",
something outside drawing the screen. `useEffect` runs it after rendering, and
again whenever the patient changes or a refresh is requested.

**Q: How do you stop double submissions?** The Save button is disabled while a
request is in flight, and the submit handler returns early if one is already running.

## 9. Trend chart and summary cards (Phase 9)

**Files:** backend `crud.py` (`get_trend`), `schemas.py` (`TrendPoint`),
`routers/symptoms.py`; frontend `components/SeverityChart.jsx`,
`components/SummaryCards.jsx`, `services/api.js` (`getTrend`), `App.jsx`

### Key terms
- **Aggregation:** combining many rows into a summary, e.g. "average severity per
  day". Like a teacher turning a stack of test papers into a class average.
- **Time zone vs UTC:** we *store* in UTC (one reference clock) but *group* by the
  patient's calendar day in **IST (UTC+05:30)**.
- **Recharts:** a React library that draws charts from a list of data points.
- **Derived data:** values worked out from data we already have instead of stored
  or fetched separately, like the summary cards, calculated from the history list.

### The trend endpoint: `GET /api/patients/{id}/trend?days=30`
Returns e.g. `[{"date": "2026-11-27", "average_severity": 4.33, "count": 3}, ...]`

How `get_trend` works, step by step:
1. Work out **today in IST** from the server clock.
2. The window is the last 30 **IST calendar days, including today**: from 00:00 IST
   29 days ago up to (not including) 00:00 IST tomorrow.
3. Ask the database (via the ORM) for this patient's entries inside the window.
4. Convert each UTC timestamp to IST and group by its IST date.
5. For each day: average = sum ÷ count, rounded to 2 decimals.
6. Return the days sorted oldest → newest. **Days with no entries are left out,
   never shown as 0**, because 0 would wrongly look like "no symptoms".

**Why the IST rule matters (the example to give in the interview):**
an entry at 00:30 IST on 21 Nov is stored as 19:00 UTC on **20 Nov**. Grouping by
UTC would put it on the wrong day. A test checks exactly this.

**Why a fixed `+05:30` offset instead of a timezone database?** India has no
daylight saving, so IST is always exactly UTC+05:30. A fixed offset is exact and
needs no extra package.

**Why group in Python instead of SQL?** SQLite has no proper timezone support, and
the data is small (at most 30 days for one patient). Python makes the IST rule
easy to read and test.

### The frontend
- **Summary cards:** Total logs (all time), Average severity (all time), Latest
  severity. Calculated from the history the page already loaded, so no extra request.
- **Chart:** the x-axis always spans the full 30 days with weekly labels, so gaps
  between logged days show as real gaps in time. The y-axis is fixed 1–10, so a
  change from 3 to 4 doesn't look dramatic. Straight lines between points (not
  smooth curves, which would suggest values on days with no data).
- **States:** loading, error, empty ("No entries in the last 30 days"), single point
  ("Log on more days to see a trend line").
- **Updates after each submit:** the same refresh that reloads the history also
  reloads the trend (`Promise.allSettled` fetches both; if one fails, the other
  still shows).
- **Disclaimer** under the chart: for discussion with a doctor, not a diagnosis.

### How it was verified (real results)
- Backend: 38 tests passed, including required tests 16–18 (daily average, 30-day
  window, empty trend) plus the IST midnight boundary, omitted gaps, the `days`
  parameter and invalid `days` values. Temporarily grouping by UTC instead of IST
  made 2 tests fail, proving they check the timezone rule.
- Browser (headless Chrome, throwaway database, 11/11 checks): card values, 4
  day-points for 5 entries, Y axis 1–10, disclaimer, cards and chart update after
  submit, single-point note, empty state, no sideways scrolling at 375px width.

### Interview Q&A
**Q: Why are days with no entries omitted instead of shown as 0?** Severity 0
doesn't exist on our 1–10 scale, and "no entry" means "not logged", not "no
symptoms". Showing 0 would mislead a doctor.

**Q: An entry is logged at 00:30 IST. Which day does it count for?** The IST day, even
though in UTC it's still the previous day. We store UTC and convert to IST only
for grouping and display.

**Q: Why is the y-axis fixed at 1–10?** If it auto-scaled, a change from 4 to 5
could fill the whole chart and look alarming. A fixed scale shows changes in
proportion.

**Q: Why compute the summary cards in the browser?** The page already has the full
history, so it's one less request and the numbers always match the table.

## 10. Error handling and edge cases (Phase 10)

The goal of this phase was to **try to break the app on purpose** and fix what broke.

### Bugs found and fixed
| Bug | What the user would have seen | Root cause | Fix |
|---|---|---|---|
| **Server errors looked like network errors** | "Can't reach the server" when the server had actually crashed | FastAPI's catch-all error handler runs *outside* the CORS layer, so the 500 response had no CORS header and the browser hid it from our code | Catch errors in our own middleware registered *before* CORS, so CORS wraps it and adds the header |
| **Double click saved twice** | Two identical entries | `submitting` is React **state**, which only updates on the next render. Two fast clicks both ran before React disabled the button | A **ref** (`useRef`) that changes instantly blocks the second submit |
| **Long word hid the Severity column** | A 500-letter word pushed Severity out of view | Tables size columns to fit their content by default | `table-layout: fixed` with set widths for Date and Severity; the Symptom column wraps |
| **Chart error had no retry** | Stuck if only the trend failed | Only the table had a "Try again" button | Retry button on the chart too |
| Awkward messages | "request is required.", "Input should be a valid string" | Pydantic's default wording | Friendly wording: "Request body is required.", "patient_id must be text." |
| Inconsistent 404/405 shape | `{"detail": ...}` vs `{"error": ...}` | FastAPI default | One handler returns `{"error": ...}` for all HTTP errors |

### Key terms
- **Middleware:** code that wraps *every* request, like security at a building
  entrance that every visitor passes through. CORS is middleware; so is our error
  catcher. **Order matters:** the one added last is the outermost layer.
- **State vs ref:** both are a component's memory. Changing **state** redraws the
  screen (on the next render); a **ref** changes immediately and doesn't redraw.
  Use a ref for "is something already in progress?" guards.
- **Edge case:** an unusual input or situation at the limits, e.g. a 500-character
  word, a double click, the server crashing, or the network being slow.

### Every case from the checklist, verified
Browser checks (headless Chrome, throwaway database), all 17 passing:
- Backend down when the page loads: history *and* chart show readable errors, each
  with "Try again"; retry works once the backend is back.
- Slow network (1.5 s delay): button disabled and shows "Saving…"; a double click
  creates exactly one entry.
- 500-character word: page doesn't overflow and Severity stays visible on desktop
  and phone.
- HTML-looking text (`<img onerror=...>`): shown as plain text, nothing executed.
- Real server error (database made read-only): "The server ran into a problem",
  typed text kept, no internal details shown, real cause written to the server log.

Backend probes: no body, text/plain body, `null` body, exactly 500 characters,
500 emoji, Hindi/Telugu text, 64/65-character patient IDs, `null` fields, huge
integers, `5.0`, a SQL-injection-looking patient ID, wrong HTTP method, unknown URL.
All handled. Backend tests: 43 passing.

### Interview Q&A
**Q: What was the hardest bug you found?** Server errors showed up as "can't reach the
server". The 500 response had no CORS header because FastAPI's catch-all handler
runs outside the CORS middleware, so the browser blocked our code from reading
it. I wrote a failing test, moved error handling into middleware inside CORS, and
the test passed.

**Q: Isn't disabling the button enough to stop double submits?** Not quite. Disabling
depends on React re-rendering, and two very fast clicks can both get in first. A
ref is updated immediately, so it reliably blocks the second one. The backend has
no duplicate detection; a production app might add an idempotency key.

**Q: How do you protect against script injection?** React renders text as text. I
tested it by saving `<img src=x onerror=...>`: it displays literally and nothing runs.

## 11. Final verification (Phase 11)

### What was checked (real results)
| Check | Result |
|---|---|
| Backend test suite (`pytest -v`) | **43 passed** (1 harmless deprecation warning from Starlette about `httpx`) |
| **Fresh clone** → new venv → `pip install -r requirements.txt` → `pytest` | 43 passed |
| Fresh clone → `npm ci` → `npm run lint` → `npm run build` | clean lint, build succeeded |
| `npm audit` | 0 vulnerabilities |
| Files tracked in git | no `.db`, `.venv`, `node_modules`, `dist` or `.env` |
| Browser suite 1: integration | 11/11 |
| Browser suite 2: chart + cards | 11/11 |
| Browser suite 3: edge cases | 17/17 |
| Browser suite 4: keyboard only | 7/7 |
| Colour contrast (WCAG AA) | all text pairs pass (5.47:1 to 14.56:1); one failure found and fixed (input borders) |

### Why a "fresh clone" check matters
"It works on my machine" isn't enough. A reviewer starts from an empty folder.
Cloning into a new folder and following only the documented commands proves the
repo contains everything needed (and nothing that shouldn't be there).

### Contrast, in plain English
**Contrast ratio** measures how much a colour stands out from its background, from
1:1 (invisible) to 21:1 (black on white). WCAG AA requires **4.5:1** for normal text
and **3:1** for things like input borders and focus outlines, so people with low
vision can see them. Our input borders were 1.81:1, too faint, and are now 3.55:1.

### What automated checks could NOT cover (on the manual checklist)
- Changing the patient dropdown with the keyboard: on macOS this opens a native
  menu that headless Chrome can't drive.
- Custom patient ID entry, chart tooltips on hover, whitespace-only description in
  the browser (covered by a backend test, not a browser test).

### Interview Q&A
**Q: How do you know a new developer could run your project?** I cloned the repo into
an empty folder and followed only the README commands: tests passed and the
frontend built.

**Q: Did you test accessibility?** Yes. I computed contrast ratios for every colour
pair (and fixed one failing border), and ran a keyboard-only script that logs an
entry using Tab, Space, arrow keys and Enter, checking for a visible focus outline
at every stop. A screen-reader test is still a manual step.

## 12. Architecture, security and code-quality review (Phase 12)

I reviewed every source file as a strict reviewer would, then fixed what I found.

### Final architecture
```
Browser (React)                                Server (FastAPI)                  Storage
┌──────────────────────────────┐   HTTP+JSON   ┌───────────────────────────────┐ ┌──────────┐
│ App.jsx      (state, loading)│ ────────────▶ │ main.py    app wiring, CORS,  │ │ SQLite   │
│ components/  (UI only)       │               │            500 + 422 handlers │ │ file     │
│ services/api.js (ONLY fetch) │ ◀──────────── │ errors.py  friendly messages  │ │          │
└──────────────────────────────┘               │ routers/   HTTP endpoints     │ │          │
                                               │ schemas.py validation rules   │ │          │
                                               │ crud.py    database work      │─▶          │
                                               │ models.py  table definition   │ │          │
                                               │ database.py engine, sessions  │ └──────────┘
                                               └───────────────────────────────┘
```
Each file has **one job**. If a reviewer asks "where is X?", there's one obvious answer.

### What the review changed
| Finding | Why it mattered | Fix |
|---|---|---|
| Database path depended on the starting folder | Starting the server from the wrong folder would create a new empty DB, which looks like data loss | Fixed absolute path: `backend/healthtrack.db` |
| Limits 64/500 repeated in 4 places | Change one and the error messages would lie | One constant each in `models.py`, used everywhere |
| `main.py` mixed wiring with message wording | Harder to read and change | Messages moved to `errors.py` |
| `utc_now()` lived far from where it's used | Confusing | Moved into `crud.py` |
| Timezone-less datetimes were silently guessed | Could store wrong times | Refused with an error |
| `Content-Type` sent on GET requests | Browser sent an extra CORS "permission" request before every load | Only sent with a body: **4 → 2 requests** per page load (measured) |
| Unused export, over-complicated check, hard-coded colours, template favicon | Dead code / clarity / polish | Cleaned up |

### Security review: what's protected
- **SQL injection:** ORM only, values sent separately from the query.
- **Script injection (XSS):** React renders text as text; tested with `<img onerror=…>`.
- **Input validation:** strict types, lengths, patterns, unknown fields rejected; the
  database's CHECK constraints are a second layer.
- **No information leaks:** 500 errors return a generic message; details only in the
  server log.
- **CORS:** only the frontend's origin may call the API from a browser.
- **Secrets:** no `.env`, `.db` or keys in git.

### Security review: known limitations (must be in the README)
- **No authentication or authorization.** Filtering by `patient_id` is *not*
  security: anyone who knows or guesses an ID can read or add that patient's logs.
- **CORS is not access control.** It only restricts browsers; tools like `curl` can
  call the API directly.
- **Patient IDs appear in URLs**, so they show up in server access logs.
- **No encryption** at rest (plain SQLite file) or in transit (HTTP in development).
- **No rate limiting** and no audit log of who viewed or changed what.
- **No duplicate detection on the server** (the frontend blocks double clicks).
- A production version would need: login, per-patient authorization, HTTPS,
  encryption at rest, audit logs, rate limiting, data-retention and privacy
  safeguards. HealthTrack is a demo and is **not** HIPAA-compliant or production-ready.

### Interview Q&A
**Q: Walk me through your architecture.** React in the browser; `api.js` is the only
file that talks to the server. FastAPI routers receive requests, Pydantic schemas
validate them, `crud.py` does the database work through SQLAlchemy, and SQLite
stores the data. Each layer has one job.

**Q: What would you change for production?** Authentication and per-patient
authorization first, then HTTPS, encryption at rest, audit logging, rate limiting,
and PostgreSQL instead of SQLite.

**Q: Did you find anything in your own code review?** Yes. The most serious was that the
database path depended on which folder the server was started from, which could
look like data loss. I made it an absolute path and added a test.

## 13. Git and GitHub (Phase 13)

### Key terms
- **Git:** a save-point system for code on my laptop. Each **commit** is a labelled
  snapshot with a message saying what changed and why.
- **GitHub:** a website that hosts git repositories online so others can see them.
  **Pushing** uploads my commits there.
- **Remote:** the online copy's address (e.g. `origin` → my GitHub repo).
- **Conventional commit messages:** a prefix saying what kind of change it is:
  `feat:` new feature · `fix:` bug fix · `test:` tests · `refactor:` restructure
  without changing behaviour · `docs:` documentation · `chore:` setup/maintenance.

### Why my history looks the way it does
Commits follow the build phases, so a reviewer can read the project's story:
data model → API → tests → UI → integration → trend → fixes → review → docs. Each
commit leaves the tests passing.

### Interview Q&A
**Q: Why many small commits instead of one big one?** Each commit is one idea, so it's
easy to review, understand and undo if needed. The history shows how the project
was built.

**Q: What did you make sure never went into git?** The database file (patient data),
`.venv` and `node_modules` (huge and re-installable), build output and any `.env`
secrets, via `.gitignore`.
