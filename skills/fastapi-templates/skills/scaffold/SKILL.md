---
name: fastapi-templates-scaffold
description: "Phase 2 of fastapi-templates — write the project tree, settings, async database wiring, app factory and health endpoint. Use when scaffolding a new FastAPI project."
---

# Phase 2 — Scaffold

Write the skeleton of the project: every directory, the settings module, the
async database wiring, the app factory, and a health endpoint — and prove it
imports and boots before the next phase starts.

## Budget

- Write at most the files in the tree below (plus one file per resource
  stub — an empty router module with a placeholder route is not a stub,
  skip it; routers come in Phase 3).
- One import check, one boot check. If either fails, fix once, re-run once,
  then report the failure instead of looping.

## Inputs

- The Phase 1 scope handoff (tier, shape, database, auth, deploy target,
  target directory).
- `references/project-template.md` — the canonical tree and file contents.
  Follow it; do not re-derive the layout from memory.

## Method

1. Create the target directory and the tree from the reference:

```text
<project>/
├── app/
│   ├── __init__.py
│   ├── main.py                 # app factory + lifespan, includes routers
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py     # get_current_user, get_db re-export
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── router.py       # aggregates resource routers
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # pydantic-settings, env only
│   │   ├── security.py         # hashing + JWT helpers
│   │   ├── database.py         # async engine, session, Base, get_db
│   │   └── errors.py           # AppError + global exception handlers
│   ├── models/                 # SQLAlchemy models, one file per resource
│   ├── schemas/                # Pydantic schemas, one file per resource
│   ├── services/               # business logic, one file per resource
│   ├── repositories/           # data access, one file per resource
│   └── middleware/             # request-id + logging middleware
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_health.py
├── .env.example                # variable NAMES only, no values
├── .gitignore                  # .env, __pycache__, .venv
├── pyproject.toml              # or requirements.txt + requirements-dev.txt
├── README.md                   # how to run, test, deploy
└── SCOPE.md                    # from Phase 1
```

Minimal shape: drop `services/` and `repositories/` (logic lives in the
router, flagged in the report as a deliberate simplification), keep the rest.

2. Write `core/config.py` from the reference: `BaseSettings` with
   `DATABASE_URL`, `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`,
   `API_V1_STR`, `CORS_ORIGINS` (explicit list, default empty). No default
   secret value — a missing `SECRET_KEY` must fail loudly at startup, never
   silently fall back to a hard-coded one.
3. Write `core/database.py`: async engine (`postgresql+asyncpg` for
   Supabase/Postgres, `sqlite+aiosqlite` for local-only), `AsyncSessionLocal`,
   `DeclarativeBase`, and `get_db` that yields a session, commits on success,
   rolls back on error. Never use the sync `Session` here.
4. Write `main.py`: `FastAPI` with a `lifespan` that disposes the engine on
   shutdown, CORS middleware with explicit origins only (never `["*"]`
   together with `allow_credentials=True`), the `/health` endpoint returning
   `{"status": "ok"}`, and `include_router(api_router, prefix="/api/v1")`.
5. Write `.env.example` (names only), `.gitignore`, `pyproject.toml` or
   requirements files, and `README.md`.
6. Verification gates — run both, record exact output:
   - `python -m compileall app tests` — must exit 0.
   - `python -c "from app.main import app; print('import ok')"` — must print ok.
   - Boot check: `uvicorn app.main:app --port 8000` in the background, then
     `curl http://127.0.0.1:8000/health` must return `{"status": "ok"}`;
     stop the server afterwards. If uvicorn is not installed, run
     `python -m pip install -r requirements.txt` first and say so in the report.

## Return schema (handoff to the orchestrator)

```markdown
## Scaffold — <project name>
- Directory: <path>
- Tree: <as written, or "per references/project-template.md">
- Files written: <count + list>
- Import check: <command + PASS/FAIL + output>
- Boot check: <command + PASS/FAIL + /health response>
- Notes: <anything the next phase must know, e.g. SQLite chosen for local-only>
```

## Rules that never bend

- No real secret, password, token, or database URL in any file. `.env`
  is git-ignored; `.env.example` has names only.
- Never write `allow_origins=["*"]` with `allow_credentials=True`.
- Never claim the scaffold works unless the import check AND the boot check
  both passed in this run.
- If a gate fails twice, stop and hand back the failure with the exact error
  — do not keep patching blindly.
