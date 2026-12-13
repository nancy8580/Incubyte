# Event Ticket Booking System

A full-stack event ticket booking app built test-first for the Incubyte TDD kata.

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, SQLite (Postgres-ready)
- **Frontend:** React, Vite, Tailwind CSS

## Backend

The backend includes the app factory, `/health`, SQLAlchemy models and Alembic
migrations; register/login with bcrypt password hashes and JWT bearer
authentication; admin-provisioned event management and search; ticket booking,
booking history, cancellation, and administrator capacity increases. Admin
emails are provisioned through `ADMIN_EMAILS`.

### Setup and run (PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
# Edit .env: set a private SECRET_KEY and add intended admin emails to ADMIN_EMAILS.
python -m alembic -c backend\alembic.ini upgrade head
python -m uvicorn app.main:create_app --factory --app-dir backend --reload
```

The API health check is available at `http://127.0.0.1:8000/health`.
Authentication endpoints are `POST /api/auth/register` and
`POST /api/auth/login`. The login response contains an `access_token` and
`token_type: bearer`; authenticated `GET /api/auth/me` returns the current
database-backed user and role for the frontend.

The event API currently supports authenticated upcoming-event listing at
`GET /api/events` and admin-only create/update/delete at
`POST /api/events`, `PUT /api/events/{id}`, and `DELETE /api/events/{id}`.
Deletion returns a conflict when an event has booking history.
`GET /api/events/search` accepts optional `name`, `venue`, `category`, `from`,
`to`, `min_price`, and `max_price` filters; supplied filters are combined.
Authenticated users can book tickets with `POST /api/events/{id}/book` and a
JSON body such as `{"tickets": 2}`. `GET /api/bookings/me` returns the
signed-in user's booking history, newest first. `POST /api/bookings/{id}/cancel`
cancels the owner's booking before the event starts and restores its seats.
Administrators can increase capacity with `POST /api/events/{id}/add-seats`
and a JSON body such as `{"seats": 10}`.
Set `SECRET_KEY` in `.env` to a private random value of at least 32 characters;
the API refuses to start with a missing or short signing key.

Run the backend tests from the repository root:

```powershell
Push-Location backend
python -m pytest -q
python -m pytest tests --cov=app --cov-report=term-missing -q
Pop-Location
```

Each pytest run creates a file-backed SQLite database in pytest's temporary
directory; the database is not shared with the app's local database.

## Frontend

Use Node.js 22.12 or newer. Keep the FastAPI server running in one PowerShell
window, then start Vite from the repository root in a second window:

```powershell
Set-Location frontend
npm install
npm run dev
```

Vite prints the local URL (usually `http://localhost:5173`). Its `/api` proxy
forwards requests to FastAPI at `http://127.0.0.1:8000`; set
`VITE_API_PROXY_TARGET` if the backend uses another address. Run the frontend
tests and production build from `frontend/` with `npm run test:run` and
`npm run build`.

The browser stores its bearer token in `sessionStorage`, so it survives reloads
in the current tab and is cleared when that tab closes. JavaScript can still
read it; an XSS flaw could steal it. Production should use HTTPS and a same-origin
reverse proxy, or configure FastAPI CORS for the deployed frontend origin.

The UI includes upcoming-event search and booking, a **My bookings** page with
eligible cancellation, and an administrator-only **Manage events** page for
creating, editing, deleting, and adding capacity. Run `npm ci` for a clean
install, `npm run test:run` for the UI suite, and `npm run build` for production
assets.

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
