# Architecture Decision Records

Private records for implementation choices. Add one entry per significant decision and never rewrite history.

## D-001 — Backend stack

**Context:** The assessment permits Django/FastAPI/Python or Node.js/TypeScript or Ruby/Rails. The developer is strongest in Python and SQL and has little production backend experience.

**Options:**

1. FastAPI with SQLAlchemy, Alembic, Pydantic, and pytest.
2. Django with Django REST Framework and built-in migrations/testing.
3. Node.js/TypeScript with Express/NestJS.

**Decision:** Use FastAPI with SQLAlchemy, Alembic, Pydantic, SQLite locally, PostgreSQL-compatible database settings, and pytest.

**Why:** FastAPI is approachable for the user's Python background, provides automatic OpenAPI schemas and strong request validation, and separates validation cleanly from service logic. SQLAlchemy/Alembic provide explicit ORM and migration practice. pytest supports isolated unit and API tests. SQLite is durable and sufficient locally; SQLAlchemy configuration will avoid SQLite-specific assumptions in application code. Node.js is excluded because the user's experience is zero.

**Why not the others:** Django would also be a strong choice, but adds a larger framework convention set and weaker fit with the user's stated comfort level? It has excellent batteries-included support. The trade is less explicit control and a longer learning surface than the proposed layered FastAPI implementation. Node.js/TypeScript is excluded for the lack of existing Node.js experience and for more time spent on unfamiliar tooling.

**Trade-offs:** Async FastAPI routes may be unnecessary for synchronous SQLAlchemy; use explicit sync SQLAlchemy sessions where simpler. SQLite behavior differs from PostgreSQL under concurrency, so production-style concurrency checks must not rely on SQLite locking alone.

**Where in code:** Backend configuration, schemas, models, repositories, services, routers, migrations, and test fixtures.

## D-002 — Frontend stack

**Context:** The assessment requires HTML5, CSS3, Tailwind, and React. The developer has weak React experience and no Node.js experience.

**Options:**

1. React with Vite, plain JavaScript, Tailwind.
2. React with TypeScript.
3. React without Tailwind using plain CSS.

**Decision:** Use React 18/19 with Vite, plain JavaScript, and Tailwind CSS.

**Why:** Plain JavaScript minimizes new syntax and tooling while Vite offers a simple development server and build. Tailwind satisfies the brief and accelerates a responsive visual system. The React model is small enough for a fresh implementer to explain: components, props, local state, effects, and API calls.

**Why not the others:** TypeScript would improve correctness but adds a new type system. Plain CSS is valid but makes visual implementation slower and less reusable. Both are viable later improvements.

**Trade-offs:** JavaScript allows runtime mistakes that TypeScript would catch. Keep clear prop/data shapes and test critical rendering and flows; use JSDoc only where it meaningfully improves maintainability.

**Where in code:** `frontend/src/components`, `frontend/src/pages`, `frontend/src/api`, and `frontend/src/App.jsx`.

## D-003 — Assumed baseline semantics

**Context:** The PDF leaves several values and security details unspecified.

**Options:**

1. Ask no clarifications and choose conservative defaults.
2. Pause implementation until every ambiguity is answered.
3. Keep options configurable and document assumptions.

**Decision:** Use a documented baseline for local implementation while preserving explicit constants/configuration for likely changes. Treat upcoming events as events whose stored start time is strictly later than server time in UTC. Admin creation will use a seeded or environment-configured admin account locally, not public self-registration. Store UTC datetimes internally and expose ISO 8601 strings.

**Why:** This keeps implementation moving while the owner can explain assumptions in the interview.

**Why not the others:** Pausing prevents progress; unbounded configuration would add complexity without assessment value.

**Trade-offs:** These assumptions may differ from hidden tests or intended behavior. We will centralize rules and timezone conversion so they can be changed with limited impact.

**Where in code:** `backend/app/config.py`, event and booking services, test fixtures, seed script, and Pydantic datetime serializers.

## D-004 — Private and public files

**Context:** The assessment requires public README/test report/chat history but asks for no private assessment or AI instructions. The interview needs personal implementation notes.

**Options:**

1. Commit every project file.
2. Keep private notes in ignored files.
3. Store private notes outside the repository.

**Decision:** Keep private working documents in the repository but ignore `CLAUDE.md`, `docs/PROJECT_GUIDE.md`, `docs/DECISIONS.md`, and the assessment PDF.

**Why:** Local notes remain easy to maintain beside the code while remaining excluded from the submission. External storage would add unnecessary synchronization friction.

**Trade-offs:** The files are not part of Git bundles or public clones, so the developer must retain them locally for interview preparation.

**Where in code:** Repository root and `docs/` private files; public `README.md` and `docs/test-report.md` remain tracked.

## D-005 — Exact money representation

**Context:** Event ticket prices and booking price snapshots must not accumulate binary floating-point rounding errors.

**Options:**

1. Store prices as floating-point values.
2. Store decimal values with a fixed precision and scale.
3. Store integer minor currency units (paise).

**Decision:** Use Python `Decimal` values backed by SQL `NUMERIC(10, 2)` for event ticket prices and the booking's per-ticket price snapshot. Store the required booking total separately as `NUMERIC(12, 2)`, computed from the snapshot and ticket count when the booking is created.

**Why:** Decimal arithmetic matches currency rules, SQLAlchemy maps it to an exact decimal database type, and a unit-price snapshot plus ticket count and persisted total satisfy the brief while making the booked amount auditable.

**Why not the others:** Floats are approximate. Integer paise are exact too, but add conversions at API and UI boundaries; they remain an option if the app adopts multiple currencies or a minor-unit API.

**Trade-offs:** Two decimal places assumes one currency precision. Serialize decimals without converting through Python `float`.

**Where in code:** `backend/app/models/event.py`, `backend/app/models/booking.py`, future schemas/services, and model tests.

## D-006 — UTC-aware timestamps

**Context:** Event and booking timestamps need consistent comparisons across clients and deployment environments.

**Options:**

1. Store naive local timestamps.
2. Store timezone-aware UTC timestamps and convert at the display boundary.
3. Store local timestamps together with an IANA timezone for each event.

**Decision:** Represent event start and booking creation as timezone-aware UTC datetimes in Python, use SQLAlchemy `DateTime(timezone=True)`, normalize inputs to UTC, and return ISO 8601 timestamps. SQLite does not reliably retain timezone metadata, so the database adapter will restore UTC awareness on reads; PostgreSQL uses timezone-aware timestamp storage.

**Why:** UTC gives one comparison timeline and avoids daylight-saving ambiguity in stored instants.

**Why not the others:** Naive times are ambiguous. Per-event local zones may be useful for display, but are outside the brief and add conversion rules to this foundation.

**Trade-offs:** The original input offset is not retained. Venue-local display can later use a venue timezone while keeping UTC as the stored instant.

**Where in code:** `backend/app/models/base.py` timestamp type, event/booking models, settings, and future Pydantic schemas.

## D-007 — Relational schema and database constraints

**Context:** Users own bookings, bookings refer to events, and allowed values and uniqueness rules are part of the assessment contract.

**Options:**

1. Use relational tables with foreign keys, check constraints, and constrained enums.
2. Store related records as JSON documents and enforce most rules in application code.
3. Use unconstrained tables and add integrity rules only in services.

**Decision:** Use SQLAlchemy 2.x declarative `User`, `Event`, and `Booking` models. Users have unique emails and a user/admin role; events have unique codes, one of concert/conference/sports/theatre, exact ticket price, and nonnegative available seats; bookings link user and event, require at least one ticket, store a confirmed/cancelled status and exact unit-price snapshot. Foreign keys preserve referential integrity. Enum values are stored portably with database check constraints.

**Why:** The relationships are naturally relational, and database constraints protect integrity even if application code changes or concurrent requests occur.

**Why not the others:** JSON documents make relationships and uniqueness harder to enforce. Service-only checks can be bypassed and can race; services will still enforce workflow rules such as availability.

**Trade-offs:** Schema changes require Alembic migrations. Event deletion will be restricted when bookings reference it so history cannot be orphaned.

**Where in code:** `backend/app/models/`, `backend/alembic/`, initial migration, and model/migration tests.

## D-008 — Admin provisioning with an environment allowlist

**Context:** Public registration is required, but registrants must not choose their own role. The assessment gives no admin creation workflow.

**Options:**
1. Promote only emails listed in the `ADMIN_EMAILS` environment setting when they register.
2. Add a private seed script that creates or promotes admin users.
3. Add an admin role to the public registration payload and rely on UI restrictions.

**Decision:** Use `ADMIN_EMAILS`, a comma-separated environment setting. Registration assigns the admin role only when the normalized email is already in that allowlist; the Pydantic registration schema rejects extra fields such as `role`.

**Why:** The deployment owner controls the environment outside the public request path. This avoids an extra seed command and makes initial local provisioning easy to demonstrate while keeping self-assignment impossible.

**Why not the others:** A seed script is workable but adds a separate password/account lifecycle and command. Trusting the submitted role is insecure because clients can bypass the UI.

**Trade-offs:** Allowlisted people still choose their own password at registration, so operators must protect the environment file and only list intended administrators. Changing the list does not demote existing accounts; role changes after account creation need a separate controlled administrative process.

**Where in code:** `backend/app/core/config.py`, `backend/app/services/auth_service.py`, `backend/app/schemas/auth.py`, `.env.example`, and auth tests.

## D-009 — Deleting events that have bookings

**Context:** Event deletion is required, while every booking must retain its user, event, amount, and status as history.

**Options:**
1. Cascade-delete bookings with the event.
2. Soft-delete/archive the event and add filtering/status behavior.
3. Reject deletion if any booking references the event.

**Decision:** Return `409 Conflict` and keep the event and its bookings whenever at least one booking exists, including cancelled bookings. Events without bookings can be deleted.

**Why:** This preserves the assessment's booking record and avoids silently erasing a user's purchase history. The existing `ON DELETE RESTRICT` foreign key provides a final integrity guard if a concurrent booking appears after the service check.

**Why not the others:** Cascading deletion destroys required history. Soft deletion can preserve it but adds lifecycle state, migration work, and decisions about whether archived events appear in each query; the brief does not request that behavior.

**Trade-offs:** An event with any historical booking cannot be removed through the API. If future product needs require hiding it, add a separate archive/cancel state rather than deleting its records.

**Where in code:** `backend/app/repositories/event_repository.py`, `backend/app/services/event_service.py`, centralized event conflict handling, and `backend/tests/test_events.py`.

## D-010 — Composable event search

**Context:** Event search needs optional text, category, time, and exact-price filters and must work with both local SQLite and PostgreSQL.

**Options:**
1. Build one SQLAlchemy `select` statement and append a bound predicate for each supplied filter.
2. Fetch all events and filter them in Python.
3. Add a database full-text search index/extension.

**Decision:** Build one SQLAlchemy statement in the event repository, adding only the supplied predicates. Name and venue use escaped, case-insensitive substring matching; category uses equality; `from`/`to` are inclusive timezone-aware UTC instants; minimum/maximum prices are inclusive exact `Decimal` comparisons. Search returns upcoming events, consistent with the event catalog. Inverted ranges are rejected by Pydantic with HTTP 422.

**Why:** The database narrows results before they cross the application boundary, and the same portable SQLAlchemy operators work for SQLite and PostgreSQL. With all filters optional and AND-combined, each query remains straightforward to inspect and explain.

**Why not the others:** Fetch-and-filter scans and transfers every event even when a narrow filter is supplied. Full-text search is unnecessary for the current fields and substring requirement, adds database-specific index/configuration work, and would not replace category/date/price predicates.

**Trade-offs:** Case-insensitive substring search generally cannot use a plain B-tree index and may scan names/venues as the table grows. If the dataset grows, add a measured search index (such as PostgreSQL trigram or SQLite FTS) behind the same repository contract.

**Where in code:** `backend/app/schemas/events.py` (`EventSearchParams` range validation), `backend/app/repositories/event_repository.py` (query predicates/order), `backend/app/services/event_service.py`, `backend/app/api/events.py`, and `backend/tests/test_event_search.py`.
