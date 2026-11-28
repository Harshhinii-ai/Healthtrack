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
