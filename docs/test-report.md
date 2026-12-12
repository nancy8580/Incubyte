# Test Report

## Backend foundation

Command (run from `backend/`): `python -m pytest -q`

Latest result: **8 passed**. The suite covers the health route, event-code
uniqueness, decimal prices, UTC-aware datetimes, booking snapshots and status,
positive ticket counts, allowed event categories, SQLite foreign-key
restrictions, and user/admin factory roles.

Alembic upgrade and downgrade both completed on a separate temporary SQLite
database. `alembic check` reported no model/migration differences after upgrade.

The test suite uses one temporary SQLite database per pytest run and cleans its
tables between tests. The initial Alembic migration was also applied and rolled
back against a separate temporary SQLite database.
