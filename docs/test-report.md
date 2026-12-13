# Test Report

Captured from the latest real local runs on 2026-12-13. Commands ran after the
backend seed/CI/docs changes; the application suite has no test skips.

## Backend — pytest and coverage

Command from `backend/`: `python -m pytest tests --cov=app --cov-report=term-missing -q`

Result: **87 passed, 95% statement coverage (696 statements, 37 missed)**.
The sole warning is an upstream Starlette deprecation about using HTTPX with
`starlette.testclient`; it does not affect the run.

| Module | Statements | Missed | Coverage |
| --- | ---: | ---: | ---: |
| `app/api/auth.py` | 21 | 0 | 100% |
| `app/api/bookings.py` | 20 | 0 | 100% |
| `app/api/events.py` | 29 | 0 | 100% |
| `app/api/exception_handlers.py` | 34 | 0 | 100% |
| `app/api/health.py` | 5 | 0 | 100% |
| `app/auth/dependencies.py` | 27 | 0 | 100% |
| `app/core/config.py` | 17 | 1 | 94% |
| `app/core/database.py` | 22 | 0 | 100% |
| `app/domain/exceptions.py` | 13 | 0 | 100% |
| `app/main.py` | 22 | 0 | 100% |
| `app/models/base.py` | 23 | 4 | 83% |
| `app/models/booking.py` | 19 | 0 | 100% |
| `app/models/enums.py` | 12 | 0 | 100% |
| `app/models/event.py` | 18 | 0 | 100% |
| `app/models/user.py` | 12 | 0 | 100% |
| `app/repositories/booking_repository.py` | 56 | 7 | 88% |
| `app/repositories/event_repository.py` | 81 | 11 | 86% |
| `app/repositories/user_repository.py` | 16 | 0 | 100% |
| `app/schemas/auth.py` | 28 | 2 | 93% |
| `app/schemas/bookings.py` | 20 | 0 | 100% |
| `app/schemas/events.py` | 49 | 0 | 100% |
| `app/security.py` | 14 | 0 | 100% |
| `app/services/auth_service.py` | 29 | 3 | 90% |
| `app/services/booking_service.py` | 43 | 3 | 93% |
| `app/services/event_service.py` | 61 | 6 | 90% |
| **Total** | **696** | **37** | **95%** |

The run also reported 100% for package `__init__.py` files (zero executable
statements). Missed lines are defensive branches, custom datetime null/offset
paths, repository no-result/error conditions, and a few validation/configuration
branches. Coverage does not establish production correctness or replace review.

```text
=============================== warnings summary ===============================
.../fastapi/testclient.py:1
  StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.

================================ tests coverage ================================
TOTAL                                      696     37    95%
87 passed, 1 warning in 4.66s
```

## Frontend — Vitest

Command from `frontend/`: `npm run test:run`

Captured Vitest output:

```text
Test Files  10 passed (10)
     Tests  24 passed (24)
  Start at  13:02:47
  Duration  1.97s (transform 697ms, setup 1.06s, import 1.09s, tests 3.55s, environment 6.35s)
```

The suite covers authentication forms and token behavior, route protection,
filter composition, booking disabled states and quantity totals, cancellation
eligibility, a user booking/cancellation journey, and admin create/edit/delete/
add-seats plus inline backend validation. `npm run build` also succeeded with
Vite 8.4.2 (48 modules transformed).

## Screenshot walkthrough

`npm run screenshots` completed with Playwright Chromium against the locally
seeded FastAPI and Vite servers. It captured seven real app screens in
`docs/screenshots/`: login, register, events, quantity confirmation, My
Bookings, mobile events, and admin management. The script signs in and books
two demo tickets before capturing history.
