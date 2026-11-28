# AI Usage Log

Running log of AI assistance. Merged into the README at the end of the project.

## Tools used
- **Claude Code** (Anthropic, model Claude Opus 5.5), running in VS Code.

## Log

### Phase 2: Environment check
- **AI did:** checked installed tool versions; confirmed that the backend libraries
  install and import correctly on Python 3.15 (test install in a throwaway folder).
- **I did:** installed Python 3.15.2 and Node.js v26.13.1 myself using the official
  installers, and ran the version checks in my own terminal.

### Phase 3: Project setup
- **AI did:** created the `backend/` and `frontend/` folder structure, the Python
  virtual environment, pinned `requirements.txt`, ran the Vite React generator,
  installed Recharts, removed the Vite demo files, and wrote `.gitignore`.
- **AI suggested:** pinning exact library versions so the project installs the
  same way on any machine.
- **I did:** _(to be filled in by me — e.g. ran `npm run build` myself)_

### Phase 4: Database and data model
- **AI did:** wrote `database.py` (engine, session, `get_db`) and `models.py`
  (`SymptomLog` table, CHECK constraints, UTC datetime handling, `utc_now()`),
  and ran a verification script against a temporary database.
- **AI suggested:** a database-level CHECK on blank descriptions (in addition to the
  required severity CHECK), and a `UTCDateTime` type so SQLite returns
  timezone-aware times.
- **I did:** _(to be filled in by me)_

### Phase 5: Validation and endpoints
- **AI did:** wrote `schemas.py`, `crud.py`, `routers/symptoms.py` and `main.py`
  (friendly 422 messages, generic 500 handler, CORS); tested the live server with
  curl on a throwaway database.
- **AI suggested:** `extra="forbid"` to reject client-sent timestamps; a patient-ID
  character pattern; returning the created record on 201.
- **AI found and fixed:** broken-JSON errors reported field `"1"` (a character
  position); positions are now ignored.
- **I did:** _(to be filled in by me)_

### Phase 6: Automated tests
- **AI did:** wrote `conftest.py` (temporary database per test, `get_db`
  override, fake clock) and `test_symptoms.py` (28 cases covering required tests
  1–15 plus extras); moved the server timestamp into `crud.py` so the clock can be
  faked; ran the suite (28 passed) and a deliberate-break check (3 failed as
  expected, then restored).
- **AI tried, blocked:** installing `httpx2` to silence a Starlette deprecation
  warning was blocked by Claude Code's permission system; kept the pinned `httpx`.
- **I did:** _(to be filled in by me)_

### Phase 7: React frontend
- **AI did:** wrote `PatientSelector`, `SymptomForm`, `SymptomTable`, `App.jsx`
  and `App.css`; ran `npm run build` and `npm run lint` (both passed); checked
  desktop and 375px mobile screenshots with headless Chrome.
- **AI suggested:** severity as 10 radio buttons with no default; timestamps
  displayed in IST; footer medical disclaimer.
- **I did:** _(to be filled in by me)_

### Phase 8: Frontend ↔ backend integration
- **AI did:** wrote `services/api.js`; connected `App.jsx` with `useEffect` loading,
  refresh after submit, loading/error/retry states; ran build + lint; wrote and ran
  a headless-Chrome end-to-end script (11/11 checks passed) against a throwaway
  database.
- **AI suggested:** a 10-second request timeout; discarding stale responses when the
  patient changes; resetting the form when the patient changes; moving loading-state
  updates out of the effect after the linter flagged it.
- **I did:** _(to be filled in by me)_

### Phase 9: Trend chart and summary cards
- **AI did:** wrote `get_trend` (IST grouping), `TrendPoint`, the `/trend` route and
  10 new trend tests; `SeverityChart`, `SummaryCards`, `getTrend`, App wiring and
  styles. Ran the backend suite (38 passed), a deliberate-break check (UTC grouping →
  2 failures), and a headless-Chrome check (11/11) on a throwaway database.
- **AI suggested:** grouping in Python with a fixed +05:30 offset; a fixed 30-day
  x-axis with weekly labels; straight lines instead of curves; computing cards from
  the loaded history; a configurable CORS origin (`HEALTHTRACK_FRONTEND_ORIGIN`).
- **AI found and fixed:** the phone layout broke words mid-word in the history table.
- **I did:** _(to be filled in by me)_

### Phase 10: Error handling and edge cases
- **AI did:** wrote a failing test proving 500 responses lacked the CORS header, then
  fixed it with error-catching middleware inside CORS; improved messages and unified
  the error shape; probed ~16 backend edge cases; wrote and ran a 17-check
  headless-Chrome edge-case script (backend down + retry, slow network + double
  click, long text, HTML text, real 500 via a read-only database).
- **AI found and fixed:** 500s shown as network errors; double click saving twice
  (fixed with `useRef`); a 500-character word hiding the Severity column (fixed
  table layout); no retry on chart errors.
- **I did:** _(to be filled in by me)_

### Phase 11: Full verification
- **AI did:** ran the full backend suite (43 passed); a fresh-clone install, test and
  build; `npm audit` (0 vulnerabilities); WCAG contrast calculations; four
  headless-Chrome suites (46/46 checks) including a keyboard-only walkthrough; wrote
  the manual test checklist in `README.md`.
- **AI found and fixed:** input/severity border contrast was 1.81:1 (now 3.55:1).
- **AI note:** the browser test scripts were run ad hoc from a scratch folder and are
  not committed.
- **I did:** _(to be filled in by me)_

### Phase 12: Architecture, security and code-quality review
- **AI did:** reviewed every backend and frontend file; applied 10 fixes (absolute DB
  path, shared field limits, `errors.py`, `utc_now` moved to `crud.py`, refusing
  naive datetimes, no `Content-Type` on GET, removed unused export, simpler severity
  check, named chart colours, new favicon); added 2 tests (45 passing); measured page
  load requests before/after (4 → 2); reran all browser suites (all passing).
- **AI suggested:** the security limitations list for the README.
- **I did:** _(to be filled in by me)_

## Still unverified
- Manual checklist (README) has not been worked through by a person yet.
- Keyboard change of the patient dropdown (macOS native menu); screen-reader use.
