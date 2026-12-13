# Gather — Event Ticket Booking

Gather is a full-stack event discovery and ticket-booking app built for the
Incubyte Software Craftsperson assessment. It supports account registration,
searching upcoming events, booking and cancelling tickets, and administrator
event management.

## Features

- FastAPI REST API with bcrypt password hashing and JWT bearer authentication.
- Role-based admin access. Admins are provisioned through `ADMIN_EMAILS` at
  registration or through the local seed script.
- SQLAlchemy 2.x, Alembic migrations, SQLite for local development, and a
  PostgreSQL-ready database URL.
- Exact decimal money values, UTC-aware event times, immutable booking price
  snapshots, and atomic seat decrement/cancellation updates.
- React single-page app with event search, accessible booking dialogs, booking
  history, admin event forms, responsive layouts, and toast feedback.
- Meaningful backend and frontend tests, a 95% backend statement-coverage run,
  and automated CI on pushes and pull requests.

## Architecture

```mermaid
flowchart LR
  Browser[React SPA<br/>Vite + Tailwind] -->|/api in development| Proxy[Vite dev proxy]
  Proxy --> Routers[FastAPI routers]
  Routers --> Schemas[Pydantic validation]
  Routers --> Services[Business services]
  Services --> Repos[SQLAlchemy repositories]
  Repos --> DB[(SQLite locally<br/>PostgreSQL-ready)]
  Routers -. Depends: bearer identity/admin .-> Auth[Auth dependencies]
  Services -. domain errors .-> Handlers[Central HTTP error mapping]
  Handlers --> Routers
```

Backend request path: router and schema validation → authentication dependency
and service rules → repository query/transaction → database → response schema.
The frontend calls one API client, which adds the bearer token and translates
FastAPI errors into messages for pages and forms. The Vite proxy is for local
development; production needs a same-origin `/api` rewrite or configured CORS.

## API endpoints

All event, booking, and admin endpoints below require a bearer token. Event
creation, update, deletion, and seat increases also require the admin role.

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Report that the API process can respond. |
| `POST` | `/api/auth/register` | Public | Register a user; role is not accepted from the client. |
| `POST` | `/api/auth/login` | Public | Verify credentials and return a JWT. |
| `GET` | `/api/auth/me` | Signed in | Return the current database-backed user and role. |
| `GET` | `/api/events` | Signed in | List upcoming events in chronological order. |
| `GET` | `/api/events/search` | Signed in | Search upcoming events by name, venue, category, date, and price ranges. |
| `POST` | `/api/events` | Admin | Create an event. |
| `PUT` | `/api/events/{id}` | Admin | Replace an event's editable details. |
| `DELETE` | `/api/events/{id}` | Admin | Delete an event without booking history. |
| `POST` | `/api/events/{id}/book` | Signed in | Book a positive whole number of available tickets. |
| `POST` | `/api/events/{id}/add-seats` | Admin | Atomically add a positive whole number of seats. |
| `GET` | `/api/bookings/me` | Signed in | List the current user's bookings, newest first. |
| `POST` | `/api/bookings/{id}/cancel` | Booking owner | Cancel before the event starts and restore seats once. |

Search accepts optional `name`, `venue`, `category`, `from`, `to`, `min_price`,
and `max_price` query parameters. Supplied filters combine with AND; date bounds
and price bounds are inclusive.

## Local setup (PowerShell)

Use Python 3.12+ and Node.js 22+. From the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
notepad .env
```

Set `SECRET_KEY` in `.env` to a private random value of at least 32 characters.
Keep the local SQLite `DATABASE_URL` from the example. Set
`ADMIN_EMAILS=admin@example.com` if you also want that email to receive admin
role through public registration. The seed script itself creates the demo
administrator directly.

Apply the migration, seed local demo data, and start the API:

```powershell
python -m alembic -c backend\alembic.ini upgrade head
python backend\seed.py
python -m uvicorn app.main:create_app --factory --app-dir backend --reload
```

In a second PowerShell window, start the UI:

```powershell
Set-Location frontend
npm ci
npm run dev
```

Open the Vite URL shown in the terminal, usually `http://localhost:5173`.
Vite forwards browser `/api` requests to FastAPI at `http://127.0.0.1:8000`.
Set `VITE_API_PROXY_TARGET` before `npm run dev` if the API uses another URL.

### Demo logins

Running `python backend\seed.py` creates or resets these local-only accounts:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@example.com` | `DemoAdmin2026!` |
| User | `user@example.com` | `DemoUser2026!` |

These fixed credentials are for local assessment demos only; do not reuse them
in a deployed environment. The seed creates upcoming bookable events, a
sold-out event, and a past event. The API intentionally omits past events from
the upcoming list; the started-event disabled state is also covered by the
`EventCard` component tests.

## Tests and screenshots

From the repository root, run the backend tests with coverage:

```powershell
Push-Location backend
python -m pytest tests --cov=app --cov-report=term-missing -q
Pop-Location
```

Run frontend tests and the production build:

```powershell
Set-Location frontend
npm ci
npm run test:run
npm run build
```

The latest captured results are in [docs/test-report.md](docs/test-report.md).
The workflow in `.github/workflows/ci.yml` runs the backend tests with coverage
and the frontend tests/build on every push and pull request.

Screenshots captured against the seeded local app:

| Screen | Screenshot |
| --- | --- |
| Login | ![Gather login screen](docs/screenshots/01-login.png) |
| Registration | ![Gather registration screen](docs/screenshots/02-register.png) |
| Events and sold-out state | ![Gather upcoming events](docs/screenshots/03-events-dashboard.png) |
| Quantity and total confirmation | ![Gather booking quantity dialog](docs/screenshots/04-booking-quantity.png) |
| Booking history | ![Gather booking history](docs/screenshots/05-my-bookings.png) |
| Mobile events | ![Gather mobile event list](docs/screenshots/06-events-mobile.png) |
| Admin event management | ![Gather admin events page](docs/screenshots/07-admin-events.png) |

To recapture them, start the seeded backend and frontend, install the browser
once with `npx playwright install chromium`, then run from `frontend/`:

```powershell
npm run screenshots
```

The screenshots and script are committed under `docs/screenshots/` and
`frontend/scripts/`.

## Optional deployment outline

No live deployment is included with this repository. A possible setup is:

1. Create a Render PostgreSQL database and a Render Python web service with
   `backend/` as its root directory.
2. Configure the service's build command as
   `python -m pip install -r requirements.txt && python -m alembic -c alembic.ini upgrade head`.
   Use `uvicorn app.main:create_app --factory --host 0.0.0.0 --port $PORT` as
   the start command.
3. Set `DATABASE_URL` to Render's PostgreSQL connection URL using the
   `postgresql+psycopg://` scheme, plus a strong `SECRET_KEY` and the
   comma-separated `ADMIN_EMAILS` value. Never use the demo credentials in
   production.
4. Deploy `frontend/` to Vercel with `npm run build` and `dist` as the output
   directory. Configure a same-origin `/api/*` rewrite to the Render service.
   The application uses relative `/api` URLs; a production rewrite is needed
   because Vite's development proxy is not part of the production build.
5. Apply the migration before serving traffic, then verify `/health`, login,
   and the configured frontend-to-API rewrite.

## My AI Usage

I used OpenAI Codex in the ChatGPT coding environment as an AI coding assistant
throughout this assessment. I gave it the assessment brief and asked it to work
in small test-first steps: add a failing test, confirm the failure, implement
the smallest change, run the tests, and document the decision. I used it to
draft and refine the FastAPI/SQLAlchemy architecture, authentication and
booking workflows, React pages and components, tests, CI configuration, seed
data, and this documentation. I also asked it to walk the user and admin flows
and capture the running app with Playwright.

I made the project choices and acceptance decisions: Python/FastAPI with
SQLAlchemy and Alembic, React with Vite and Tailwind, the four event categories,
admin provisioning, booking/cancellation rules, and the local demo flow. I
used the reported test results and captured user/admin journeys to judge
changes, and steered corrections where an action used the wrong booking ID or
error feedback was confusing. The most important implementation choices were
recorded in `docs/DECISIONS.md` for review. The code's 95% backend
statement coverage is a useful check of tested branches, not proof that I
understand the design; I am using the private project guide to prepare to
explain each layer and trade-off myself.

AI made it practical to maintain a strict red-green rhythm across a full stack
and to surface edge cases such as overselling and repeated cancellation. It
also produced code that needed verification: I relied on failing tests, full
suite runs, a production build, and real user/admin browser walkthroughs rather
than treating generated output as correct by default. I will explain the
trade-offs and code paths in my own words during the interview.

## Assessment notes

The private project guide is kept locally for interview preparation. The
architecture decision log is committed for assessment review. The assessment
PDF is a reference only and is excluded from Git. The assessment's required
API, UI, tests, screenshots, README, and test report are in this repository.
