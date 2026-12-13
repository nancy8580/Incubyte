# Test Report

## Backend foundation and authentication

Command (run from `backend/`): `python -m pytest -q`

Latest result: **87 passed; 95% application statement coverage**. Run from `backend/` with
`python -m pytest tests --cov=app --cov-report=term-missing -q` for statement
coverage. The three current-user endpoint tests also prove authentication,
identity, and role values returned to the frontend.
The suite covers the health route, event-code
uniqueness, decimal prices, UTC-aware datetimes, booking snapshots and status,
positive ticket counts, allowed event categories, SQLite foreign-key
restrictions, password hashing, registration and login validation, JWT
authentication failures, admin authorization/provisioning, event validation,
upcoming sorting, duplicate-code conflicts, and booking-history deletion rules.
Search tests cover each text/category/date/price filter, inclusive range
boundaries, combined filters, authentication, and inverted-range rejection.
Initial booking tests verify whole positive ticket counts, reject counts above
availability without changing seats, confirm valid requests decrement seats,
and reject past events without changing seats.
Booking persistence tests verify owner, event, ticket count, exact total, UTC
booking time, confirmed status, and that later event price changes do not alter
the booking snapshot.
The simultaneous last-seat test confirms only one of two competing requests
can create a booking.
My Bookings tests verify authentication, owner-only results, newest-first order,
and an empty list for users without bookings.
Cancellation tests cover owner privacy, missing bookings, past events, repeat
requests, atomic seat restoration, and concurrent cancellation attempts.
Add-seats tests cover admin authorization, positive whole-number validation,
missing events, capacity increases, and unchanged seats on rejected input.
Configuration tests prove startup settings require an explicit JWT secret of at
least 32 characters. Additional edge tests reject a token whose user no longer
exists and confirm a failed booking insert rolls back its earlier seat update.

pytest reports one upstream Starlette deprecation warning about using HTTPX's
TestClient backend. It does not affect the result; the suite remains green.

Alembic upgrade and downgrade both completed on a separate temporary SQLite
database. `alembic check` reported no model/migration differences after upgrade.

The test suite uses one temporary SQLite database per pytest run and cleans its
tables between tests. The initial Alembic migration was also applied and rolled
back against a separate temporary SQLite database.

## Frontend

Command (run from `frontend/`): `npm run test:run`

Latest result: **24 passed across 10 test files**. React Testing Library tests cover login validation,
trimmed valid submission, and server-error display; registration password
confirmation and submitted public fields; combinable event filters and clearing;
bearer-token attachment, 401 logout, and query construction; redirecting an
unauthenticated dashboard visitor to login; and redirecting an authenticated
visitor to login after a protected request returns 401. New component tests prove
event booking is disabled with a reason when sold out or started, ticket counts
must be whole and within availability, exact totals appear before booking, and
only eligible bookings offer cancellation. App and journey tests prove normal
users do not see admin controls, user booking/cancellation works through the UI,
and admins can create, edit, delete, and add seats while seeing backend validation
errors inline.

`npm run build` completed successfully with Vite. The full backend run currently
reports one upstream Starlette deprecation warning about HTTPX's TestClient
backend; it does not affect test results.
