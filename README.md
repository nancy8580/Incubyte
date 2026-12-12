# Event Ticket Booking System

A full-stack event ticket booking app built test-first for the Incubyte TDD kata.

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, SQLite (Postgres-ready)
- **Frontend:** React, Vite, Tailwind CSS

## Backend foundation (current)

The backend currently contains the app factory, `/health`, SQLAlchemy models,
and the initial Alembic migration. Business endpoints are not implemented yet.

### Setup and run (PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
python -m alembic -c backend\alembic.ini upgrade head
python -m uvicorn app.main:create_app --factory --app-dir backend --reload
```

The API health check is available at `http://127.0.0.1:8000/health`.

Run the backend tests from the repository root:

```powershell
Push-Location backend
python -m pytest -q
Pop-Location
```

Each pytest run creates a file-backed SQLite database in pytest's temporary
directory; the database is not shared with the app's local database.

## My AI Usage

This section will be completed as the project is built, with the tools used,
how I used them, and my reflection on their effect on my workflow.

## Repository layout

| Folder      | Contents                                   |
|-------------|--------------------------------------------|
| `backend/`  | FastAPI REST API and its pytest suite      |
| `frontend/` | React single-page application              |
| `docs/`     | Test report and other public documentation |
| `prompts/`  | Raw AI chat history used during the kata   |
