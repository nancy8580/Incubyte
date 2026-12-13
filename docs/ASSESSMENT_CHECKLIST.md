# Incubyte assessment requirement audit

Source reviewed: `Event Ticket Booking System Incubyte Assessment.pdf` (four
pages, original local filename). This maps the brief to the implementation and
the test that demonstrates each behavior. Tests are listed by module/name;
frontend tests use Vitest and React Testing Library.

| Requirement | Where implemented | Test that proves it / status |
| --- | --- | --- |
| Python REST backend with persistent database | `backend/app`, SQLAlchemy models, SQLite default, PostgreSQL driver | `backend/tests/test_models.py`; persistent SQLite test fixture in `backend/tests/conftest.py` |
| Alembic schema migration | `backend/alembic/versions/241b5379a3f4_initial_schema.py` | Migration was applied/downgraded and `alembic check` reported no differences (manual migration verification) |
| Register and login | `backend/app/api/auth.py`, `backend/app/services/auth_service.py` | `test_register_hashes_password_and_returns_public_user`; `test_login_returns_jwt_and_token_authenticates_current_user` |
| Token-based endpoint authentication | `backend/app/security.py`, `backend/app/auth/dependencies.py` | `test_protected_route_rejects_missing_bearer_token`; `test_protected_route_rejects_expired_or_garbage_token` |
| `POST /api/auth/register` | `backend/app/api/auth.py` | `backend/tests/test_auth.py`: registration, duplicate email, invalid email/weak password, role self-assignment |
| `POST /api/auth/login` | `backend/app/api/auth.py` | `test_login_returns_jwt_and_token_authenticates_current_user`; `test_login_rejects_wrong_password` |
| Admin-only `POST /api/events` | `backend/app/api/events.py`, `EventService` | `test_admin_can_create_event`; `test_non_admin_cannot_create_update_or_delete_events` |
| Authenticated `GET /api/events` returns upcoming events | `EventRepository.list_upcoming()` | `test_authenticated_event_list_contains_only_upcoming_sorted_events` |
| Authenticated `GET /api/events/search` with name, venue, category, dates, prices | `EventSearchParams`, `EventRepository.search_upcoming()` | `backend/tests/test_event_search.py`: each individual filter, combined filters, and inverted ranges |
| Admin-only `PUT /api/events/{id}` | `backend/app/api/events.py`, `EventService.update()` | `test_admin_can_update_event`; `test_duplicate_event_code_on_update_returns_clear_conflict` |
| Admin-only `DELETE /api/events/{id}` | `backend/app/api/events.py`, `EventService.delete()` | `test_admin_can_delete_event_without_bookings`; `test_event_with_booking_cannot_be_deleted_and_history_is_preserved` |
| Authenticated `POST /api/events/{id}/book` | `backend/app/api/bookings.py`, `BookingService.book()` | `backend/tests/test_bookings.py`: valid, invalid, past, rollback, and concurrent-last-seat cases |
| Authenticated `GET /api/bookings/me` | `backend/app/api/bookings.py`, `BookingService.list_for_user()` | `test_my_bookings_returns_only_owner_records_newest_first`; auth and empty-list cases |
| Owner-only `POST /api/bookings/{id}/cancel` | `backend/app/api/bookings.py`, `BookingService.cancel()` | `backend/tests/test_booking_cancellation.py`: owner, private 404, started, repeat, and concurrent cases |
| Admin-only `POST /api/events/{id}/add-seats` | `backend/app/api/events.py`, `EventRepository.add_seats()` | `backend/tests/test_add_seats.py`: admin, auth, input, unknown event, and increment cases |
| Event has ID, unique code, name, venue, category, date/time, price, seats | `backend/app/models/event.py`; enum in `backend/app/models/enums.py` | `test_event_has_exact_price_utc_start_and_constrained_category`; `test_event_code_is_unique` |
| Unique event code on both creation and update returns a clear conflict | Service check plus database unique constraint and central error handler | `test_duplicate_event_code_on_create_returns_clear_conflict`; `test_duplicate_event_code_on_update_returns_clear_conflict` |
| Ticket count is a whole number ≥1 and no more than available seats | `BookingCreateRequest`, conditional repository update | `test_ticket_count_must_be_a_whole_number_at_least_one`; `test_ticket_count_cannot_exceed_available_seats` (seats unchanged asserted) |
| Past event cannot be booked | Atomic event-start predicate and service classification | `test_past_event_cannot_be_booked_and_seats_remain_unchanged` |
| Booking stores user/event/count/price-at-booking/total/time/status | `Booking` model and `BookingResponse` | `test_booking_persists_owner_event_price_snapshot_time_and_confirmed_status`; snapshot model test |
| Competing requests cannot oversell the last seat | Conditional atomic SQL `UPDATE` and rowcount check | `test_concurrent_requests_cannot_book_the_same_last_seat` |
| Only owner can cancel; cancellation must be before event start; repeat is rejected | Conditional state transition and same-transaction seat increment | `backend/tests/test_booking_cancellation.py`: other-user, started, twice, atomic-seat and concurrency cases |
| Registration/login forms | `frontend/src/pages/LoginPage.jsx`, `RegisterPage.jsx`; form components | `LoginForm.test.jsx`; `RegisterForm.test.jsx` |
| Upcoming-events dashboard | `frontend/src/pages/DashboardPage.jsx`, `EventGrid`, `EventCard` | `UserJourney.test.jsx`; `EventCard.test.jsx` |
| Search and filter controls | `frontend/src/components/events/FilterPanel.jsx`, API client | `FilterPanel.test.jsx`; `client.test.js` |
| Book button, quantity picker, unavailable states, total before confirm | `EventCard.jsx`, `BookingDialog.jsx`, `DashboardPage.jsx` | `EventCard.test.jsx`; `BookingDialog.test.jsx`; `UserJourney.test.jsx` |
| My Bookings with eligible Cancel action | `MyBookingsPage.jsx`, `BookingHistoryList.jsx`, confirmation dialog | `BookingHistoryList.test.jsx`; `UserJourney.test.jsx` |
| Admin add/update/delete/add-seats UI | `AdminEventsPage.jsx`, `AdminEventForm.jsx`, `AdminEventRow.jsx` | `AdminJourney.test.jsx` |
| Admin controls hidden from normal users | `App.jsx`, `AuthContext.jsx`, conditional admin nav | `App.test.jsx`: `keeps admin controls hidden and blocks the admin page for a regular user` |
| Modern responsive and usable frontend | `frontend/src/styles.css`, accessible labels/dialogs, loading/empty/error/toast states | `npm run build`; responsive layout manually reviewed in Playwright screenshot `docs/screenshots/06-events-mobile.png`; component tests cover accessible state messages |
| TDD red-green-refactor and meaningful tests | Git history and backend/frontend test suites | Test-first commits precede feature commits; latest runs are in `docs/test-report.md` |
| Clean, readable code with clear naming and documentation | Layered modules, schema docstrings, comments explaining non-obvious invariants | Code review, tests, and [private project guide](PROJECT_GUIDE.md) (not committed) |
| Frequent Git commits with AI co-author trailer | Git commit history | Recent test/feature/refactor commits include the required trailer. Two earlier decision-log commits (`d43af27`, `99c023c`) do not; they are already in `origin/main`, so correcting them requires a force-push/history rewrite. Nancy chose to keep history and push the decision log going forward. |
| AI tool, usage, decisions, reflection documented | `README.md`, **My AI Usage** | Manual documentation review |
| Comprehensive setup/run instructions and endpoint list | `README.md` | Manual PowerShell command review; setup commands were exercised locally (equivalent macOS commands) |
| Screenshots of final application | `docs/screenshots/*.png`, captured by Playwright | `frontend/scripts/capture-screenshots.js` completed against seeded app |
| Test report | `docs/test-report.md` | Regenerated from real pytest-cov and Vitest output |
| Raw AI session history in `prompts/` | `prompts/` currently has only `.gitkeep` | **Outstanding manual deliverable:** exact raw session export must be copied by the user; see final instructions |
| Public repository link or verified Git bundle | Not created in this workspace | **Submission choice/manual step:** publish the repository or create and verify a bundle |
| Fresh repository and first commit after assessment receipt | Initial repository commit `fc35d9f` | **Verify receipt timestamp manually:** Git first commit is 2026-12-12; compare it with when the brief was received |
| Optional live deployment | README includes a Render + Vercel outline; no app deployed | Optional; not represented as completed |

## Audit outcome

Core product/API requirements are implemented and have automated tests. The
remaining submission tasks are the raw AI transcript files, choosing and
providing a public repository link or bundle, and confirming the initial commit
postdates receipt of the brief. Deployment is optional and not done.
