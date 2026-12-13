# Architecture Decision Records

Public record of implementation choices. Add one entry per significant decision and preserve earlier decisions as the project evolves.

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

## D-011 — Concurrency-safe seat reservation

**Context:** Two booking requests can arrive together while only one seat remains. A read/check/write sequence can let both requests observe that seat before either stores its decrement.

**Options:**
1. Check availability in application code, then write the new count.
2. Lock the event row with `SELECT ... FOR UPDATE` while checking and booking.
3. Add a version column and use optimistic concurrency with retries.
4. Execute one conditional `UPDATE` that decrements only when `seats_available >= requested_tickets`, then check that exactly one row was affected.

**Decision:** Use option 4. In the same transaction, issue an atomic conditional update with event ID, UTC start-time, and available-seat predicates. Require `rowcount == 1`; otherwise read current event state to distinguish not found, already started, or insufficient seats. After a successful update, read the locked row's current ticket price, insert the booking snapshot, and commit both changes together.

**Why:** The database evaluates the condition and decrement as one write, so competing requests cannot both claim the same remaining seat. SQLite serializes its writes and PostgreSQL protects the updated row until transaction commit, while both support the conditional update and affected-row check. If inserting the booking fails, the transaction rollback restores the seat count.

**Why not the others:** Application-only checks race because separate requests can both read the same count. `FOR UPDATE` works for PostgreSQL but SQLite does not provide equivalent row locks, so local tests would not exercise the same protection. A version column can work but requires a migration, conflict responses/retries, and extra state when a conditional seat update already expresses the invariant directly.

**Trade-offs:** A zero-row update requires a follow-up read to return a useful error. Under heavy contention, losers may wait on the database write lock before receiving that response.

**Where in code:** `backend/app/repositories/booking_repository.py` (conditional update and rowcount), `backend/app/services/booking_service.py` (failure classification/orchestration), and the concurrent last-seat test in `backend/tests/test_bookings.py`.

## D-012 — Cancellation ownership and seat restoration

**Context:** A user may cancel only their own confirmed booking before the event starts. Cancellation must return seats once even if duplicate requests arrive together.

**Options:**
1. Return 403 when a booking exists but belongs to someone else.
2. Return the same 404 used for a missing booking.
3. Load/check status in application code, then update booking and seats separately.
4. Atomically transition a confirmed owned booking to cancelled while its event is future, then restore seats in the same transaction.

**Decision:** Use 404 for both unknown and non-owned booking IDs so clients cannot probe another user's booking IDs. Use 409 for an already-cancelled booking or a booking whose event has started. The repository performs a conditional booking UPDATE on ID, owner, confirmed status, and future-event predicate; only if one row changes does it increment the event's seats and commit both changes together.

**Why:** The database state transition makes concurrent cancel requests single-winner; the transaction prevents a cancelled booking without restored seats or restored seats without a cancelled booking. The status condition makes repeat cancellation return a conflict without incrementing availability again.

**Why not the others:** 403 confirms that another user's booking exists, which leaks ownership information. Separate application check/update permits two requests to both return seats. A naive SQL update without owner/status/time conditions can cancel the wrong booking or repeat a seat restoration.

**Trade-offs:** A legitimate user also receives 404 for a mistyped ID, and must distinguish only from their own booking list. Database contention can delay the losing concurrent request until the winning transaction commits.

**Where in code:** `backend/app/api/bookings.py`, `backend/app/services/booking_service.py`, `backend/app/repositories/booking_repository.py`, central domain error mapping, and cancellation tests.

## D-013 — Atomic event capacity increases

**Context:** Administrators can add seats while other administrators may be changing the same event at the same time.

**Options:**
1. Read the current capacity in Python, add the requested count, and write the result.
2. Use one SQL arithmetic UPDATE that adds the requested count to the stored value.

**Decision:** Use the arithmetic UPDATE in `EventRepository.add_seats()` and return the refreshed event. A missing target is reported as 404; the request schema requires a strict positive integer.

**Why:** The database applies each increment to the latest stored value, so overlapping requests do not overwrite one another. This is also a small, portable operation supported by SQLite and PostgreSQL.

**Why not the others:** Read/modify/write in Python can lose one increment when concurrent requests both read the same starting capacity.

**Trade-offs:** This endpoint only increases capacity; reducing seats needs a separate rule that accounts for already-confirmed bookings.

**Where in code:** `backend/app/schemas/events.py` (`AddSeatsRequest`), `backend/app/api/events.py`, `backend/app/services/event_service.py`, `backend/app/repositories/event_repository.py`, and `backend/tests/test_add_seats.py`.

## D-014 — Require an explicit JWT signing secret

**Context:** A predictable fallback signing secret would let anyone who knows the default mint valid tokens if deployment configuration is missing.

**Options:**
1. Keep a documented development-only fallback string.
2. Require `SECRET_KEY` from environment or `.env` and reject values shorter than 32 characters.
3. Generate a random key automatically on each process start.

**Decision:** Require an explicit secret of at least 32 characters. The example environment file contains a placeholder that must be replaced with a random value.

**Why:** Misconfiguration now fails at startup instead of silently weakening token signatures. A stable explicit value also preserves tokens across process restarts.

**Why not the others:** A fixed fallback is predictable. A per-start generated key invalidates every user's token after restart and conceals missing deployment configuration.

**Trade-offs:** First-time setup requires generating a secret before starting the API; local tests provide their own test-only secret.

**Where in code:** `backend/app/core/config.py`, `.env.example`, and `backend/tests/test_config.py`.

## D-015 — Frontend API routing and token storage

**Context:** The browser UI must call FastAPI during local development and retain authentication while navigating or refreshing the tab.

**Options:**
1. Call FastAPI on a separate origin and configure CORS for the local Vite origin.
2. Proxy `/api` through Vite during development and use a same-origin reverse proxy in deployment.
3. Keep the bearer token only in React memory, store it in `sessionStorage` or `localStorage`, or change the backend to issue an HttpOnly cookie.

**Decision:** Vite proxies `/api` to FastAPI. Store the returned bearer token in `sessionStorage`; the shared API client attaches it and clears it on any 401 response.

**Why:** The proxy avoids development CORS setup and gives the browser one origin. Session storage survives reloads in the current tab while clearing when that tab closes. Centralizing token attachment and unauthorized handling keeps individual components free of authentication plumbing.

**Why not the others:** Direct cross-origin requests add CORS configuration to local setup. Memory storage loses authentication on reload; local storage keeps the token longer than needed. An HttpOnly cookie is safer from JavaScript-based token theft but requires backend cookie issuance, credentialed CORS or same-origin deployment, and CSRF protections that the bearer API does not currently provide.

**Trade-offs:** Session storage remains readable by page JavaScript, so an XSS vulnerability could steal the token. Production should use HTTPS and a same-origin proxy; a future cookie migration should include CSRF defenses.

**Where in code:** `frontend/vite.config.js`, `frontend/src/api/client.js`, `frontend/src/auth/AuthContext.jsx`, and the frontend request-flow guide.

## D-016 — Interpret event date filters in the browser's local timezone

**Context:** The event search API compares timezone-aware instants, while a date input returns a calendar day without a timezone.

**Options:**
1. Treat selected days as UTC calendar days.
2. Treat selected days in the browser's local timezone and convert day boundaries to UTC instants.
3. Ask the user to choose a timezone for every search.

**Decision:** Treat `from` as the start of that selected local day and `to` as the end of that selected local day, then send both as UTC ISO timestamps.

**Why:** This matches what a user expects when filtering events by a date on their own device, and it lets the API keep its timezone-aware instant contract.

**Why not the others:** UTC day boundaries can omit events that appear on the selected local day. A timezone picker is unnecessary complexity for this assessment.

**Trade-offs:** The same search dates can correspond to different UTC ranges for users in different timezones. The filter panel labels that its dates use local time.

**Where in code:** `frontend/src/components/events/FilterPanel.jsx` (`localDateBoundary`) and the event search API client.

## D-017 — Display event prices in Indian rupees

**Context:** The API stores and returns exact decimal prices but the assessment does not define a currency code.

**Options:**
1. Show the raw decimal amount without a currency symbol.
2. Assume Indian rupees based on the assessment's India context.
3. Add currency as an event field and support multiple currencies.

**Decision:** Show the exact returned decimal with an `₹` prefix in cards and filters.

**Why:** The assessment context and user's local timezone are India-based, and a currency marker makes the displayed amount understandable while preserving the backend's decimal text.

**Why not the others:** An unlabeled number is ambiguous. Multi-currency data is outside the current model and would require currency storage and conversion rules.

**Trade-offs:** The UI assumes all event prices are INR because the backend has no currency field. If the product adds other markets, currency should become explicit event data rather than a client guess.

**Where in code:** `frontend/src/components/events/EventCard.jsx` and `frontend/src/components/events/FilterPanel.jsx`.

## D-018 — Load the current user from the database after login

**Context:** The frontend must show administrator tools only to administrators. The JWT contains a user identifier and expiry, not a role, so the browser cannot safely infer the role from the token.

**Options:**
1. Put role in the signed JWT and trust its claim until the token expires.
2. Add `GET /api/auth/me` and load the current user/role from the database.
3. Let the frontend show admin controls to everyone and rely only on backend authorization errors.

**Decision:** Add the authenticated `GET /api/auth/me` response and load it after login or when restoring a saved token. The admin route and navigation use this database-backed role; backend `require_admin` remains the actual authorization boundary.

**Why:** Role changes take effect without waiting for token expiry, and users get a coherent UI before attempting restricted actions. The server still independently checks every admin endpoint.

**Why not the others:** A JWT role can become stale after a role change. Showing admin controls to all users creates confusing failures and does not meet the intended role-aware interface.

**Trade-offs:** Login now makes one extra request. If `/me` fails, the frontend clears the just-issued token rather than creating an authenticated session with unknown role.

**Where in code:** `backend/app/api/auth.py`, `backend/app/schemas/auth.py`, `frontend/src/api/client.js`, `frontend/src/auth/AuthContext.jsx`, `frontend/src/App.jsx`, and their tests.

## D-019 — Include event context in booking-history responses

**Context:** Booking history must continue to show event name, venue, and start time for past or deleted-from-upcoming events, and must decide whether cancellation is still allowed.

**Options:**
1. Return only booking fields and make the frontend separately search upcoming events for event details.
2. Add event summary fields to the booking response and eager-load the related event for the history query.
3. Store a full copy of mutable event details on each booking.

**Decision:** Return `event_name`, `event_venue`, and `event_starts_at` as read-only response fields derived from the related event. `list_for_user()` eager-loads the event so rendering does not need a second call per booking.

**Why:** History remains understandable for events that are no longer upcoming, and cancellation visibility can compare the authoritative event start. A single joined query avoids a request per booking.

**Why not the others:** Upcoming search omits past events and would make historic rows incomplete. Copying all event details adds duplicated mutable data without an assessment requirement; the existing deletion rule protects booking history from event deletion.

**Trade-offs:** The booking response has three additional read-only fields and its repository query joins the event relation.

**Where in code:** `backend/app/schemas/bookings.py`, `backend/app/repositories/booking_repository.py`, `frontend/src/components/bookings/BookingHistoryList.jsx`, and My Bookings tests.

## D-020 — Keep demo data in a repeatable local seed script

**Context:** The assessment needs demo admin/user logins and events that show bookable, sold-out, and past-event conditions. Demo rows should not be inserted by production migrations.

**Options:**
1. Add fixed demo users/events in the initial migration.
2. Create an idempotent local seed script that runs after migrations.
3. Ask the user to create all demo records through the UI by hand.

**Decision:** Use `backend/seed.py` after `alembic upgrade head`. It creates or resets two named local demo accounts and upserts event rows by stable codes. It clears the demo user's prior bookings so the Playwright walkthrough is repeatable.

**Why:** Schema changes remain separate from sample data, and a new developer can recreate the same screenshots and account roles with one command.

**Why not the others:** Demo credentials in a migration would be applied to every environment. Manual setup is slow and introduces inconsistent event states.

**Trade-offs:** Fixed demo passwords are intentionally unsuitable for production. The script assumes a trusted local database and a migration has already created the schema.

**Where in code:** `backend/seed.py`, `.env.example`, README setup instructions, and Playwright screenshot script.

## D-021 — Capture screenshots from the running application with Playwright

**Context:** Screenshots must reflect the finished responsive UI and be reproducible rather than drawn or edited by hand.

**Options:**
1. Capture screens manually from a browser and store one-off files.
2. Use an automated browser script against the seeded local services.
3. Generate UI images from static mockup HTML.

**Decision:** Use Playwright Chromium from `frontend/scripts/capture-screenshots.js` to sign in as demo user/admin, book tickets to populate history, resize to a mobile viewport, and save full-page PNG files under `docs/screenshots/`.

**Why:** The files show the actual application and can be regenerated after changes by running one script.

**Why not the others:** Manual capture is harder to repeat consistently; mockups do not prove that the real app renders correctly.

**Trade-offs:** Capturing requires the API, Vite, seed data, and a locally installed Playwright browser. The script changes local demo booking data; rerunning the seed resets it.

**Where in code:** `frontend/scripts/capture-screenshots.js`, `frontend/package.json`, `backend/seed.py`, and `docs/screenshots/`.

## D-022 — Split CI into independent backend and frontend jobs

**Context:** A push should validate both the API and browser app and must not depend on a developer's machine or local database.

**Options:**
1. Run only backend CI and rely on manual frontend checks.
2. Run both ecosystems in one sequential job.
3. Run independent backend and frontend jobs on each push (and pull request).

**Decision:** Use two GitHub Actions jobs. The backend job installs `backend/requirements.txt` and runs pytest with terminal and XML coverage output against SQLite. The frontend job uses Node 22, runs `npm ci`, Vitest, and the Vite production build.

**Why:** Both stacks are checked consistently, and independent jobs provide clear failures without sharing unrelated setup.

**Why not the others:** A backend-only workflow misses frontend regressions. A single job spends time installing both stacks serially and couples their failure reporting.

**Trade-offs:** CI does not yet upload coverage artifacts or run a live-browser E2E suite; the Playwright screenshots are generated locally.

**Where in code:** `.github/workflows/ci.yml`.
