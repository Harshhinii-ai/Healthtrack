# HealthTrack Learning Guide

My notes on how the project works, written so I can explain it in my own words.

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
