from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import event as sqlalchemy_event
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Event, User
from app.repositories.booking_repository import BookingRepository
from app.security import create_access_token

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


def _headers(user: User) -> dict[str, str]:
    token = create_access_token(user.id, TEST_SECRET_KEY)
    return {"Authorization": f"Bearer {token}"}


def _book(client, event_id: int, user: User, tickets: object):
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=_headers(user),
    )


def _available_seats(session: Session, event_id: int) -> int:
    return session.scalar(select(Event.seats_available).where(Event.id == event_id))


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", True])
def test_ticket_count_must_be_a_whole_number_at_least_one(
    client, db_session: Session, event_factory, user_factory, tickets
):
    event = event_factory(seats_available=5)
    user = user_factory()
    starting_seats = _available_seats(db_session, event.id)

    response = _book(client, event.id, user, tickets)

    assert response.status_code == 422
    assert response.json().get("detail")
    assert _available_seats(db_session, event.id) == starting_seats
    assert db_session.scalar(select(Booking).where(Booking.event_id == event.id)) is None


def test_ticket_count_cannot_exceed_available_seats(
    client, db_session: Session, event_factory, user_factory
):
    event = event_factory(seats_available=5)
    user = user_factory()
    starting_seats = _available_seats(db_session, event.id)

    response = _book(client, event.id, user, 6)

    assert response.status_code == 409
    assert "available" in response.json()["detail"].lower()
    assert _available_seats(db_session, event.id) == starting_seats
    assert db_session.scalar(select(Booking).where(Booking.event_id == event.id)) is None


def test_valid_ticket_count_is_accepted_and_reduces_seats(
    client, db_session: Session, event_factory, user_factory
):
    event = event_factory(seats_available=5, ticket_price=Decimal("12.50"))
    user = user_factory()

    response = _book(client, event.id, user, 3)

    assert response.status_code == 201
    assert _available_seats(db_session, event.id) == 2


def test_booking_requires_authentication(client, event_factory):
    event = event_factory()

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 1},
    )

    assert response.status_code == 401


def test_past_event_cannot_be_booked_and_seats_remain_unchanged(
    client, db_session: Session, event_factory, user_factory
):
    event = event_factory(
        starts_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        seats_available=5,
    )
    user = user_factory()
    starting_seats = _available_seats(db_session, event.id)

    response = _book(client, event.id, user, 1)

    assert response.status_code == 409
    assert "past" in response.json()["detail"].lower()
    assert _available_seats(db_session, event.id) == starting_seats
    assert db_session.scalar(select(Booking).where(Booking.event_id == event.id)) is None


def test_booking_persists_owner_event_price_snapshot_time_and_confirmed_status(
    client, db_session: Session, event_factory, user_factory
):
    event = event_factory(
        ticket_price=Decimal("12.50"),
        seats_available=5,
    )
    user = user_factory()
    before_booking = datetime.now(timezone.utc)

    response = _book(client, event.id, user, 3)

    after_booking = datetime.now(timezone.utc)
    assert response.status_code == 201
    booking = db_session.scalar(select(Booking).where(Booking.event_id == event.id))
    assert booking is not None
    assert booking.user_id == user.id
    assert booking.event_id == event.id
    assert booking.tickets == 3
    assert booking.unit_price_snapshot == Decimal("12.50")
    assert booking.total_price == Decimal("37.50")
    assert before_booking <= booking.booked_at <= after_booking
    assert booking.booked_at.utcoffset().total_seconds() == 0
    assert booking.status.value == "confirmed"

    event = db_session.get(Event, event.id)
    event.ticket_price = Decimal("99.00")
    db_session.commit()
    db_session.refresh(booking)

    assert booking.unit_price_snapshot == Decimal("12.50")
    assert booking.total_price == Decimal("37.50")


def test_concurrent_requests_cannot_book_the_same_last_seat(
    test_database_url, db_session: Session, event_factory, user_factory
):
    from app.core.config import Settings
    from app.main import create_app
    from fastapi.testclient import TestClient

    event = event_factory(seats_available=1)
    first_user = user_factory()
    second_user = user_factory()
    first_headers = _headers(first_user)
    second_headers = _headers(second_user)
    db_session.commit()

    first_app = create_app(
        Settings(database_url=test_database_url, secret_key=TEST_SECRET_KEY)
    )
    second_app = create_app(
        Settings(database_url=test_database_url, secret_key=TEST_SECRET_KEY)
    )
    update_barrier = Barrier(2)

    def wait_before_event_update(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("UPDATE EVENTS"):
            update_barrier.wait(timeout=5)

    sqlalchemy_event.listen(first_app.state.engine, "before_cursor_execute", wait_before_event_update)
    sqlalchemy_event.listen(second_app.state.engine, "before_cursor_execute", wait_before_event_update)

    try:
        with (
            TestClient(first_app, raise_server_exceptions=False) as first_client,
            TestClient(second_app, raise_server_exceptions=False) as second_client,
        ):
            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(
                    first_client.post,
                    f"/api/events/{event.id}/book",
                    json={"tickets": 1},
                    headers=first_headers,
                )
                second = pool.submit(
                    second_client.post,
                    f"/api/events/{event.id}/book",
                    json={"tickets": 1},
                    headers=second_headers,
                )
                responses = [first.result(timeout=10), second.result(timeout=10)]
    finally:
        first_app.state.engine.dispose()
        second_app.state.engine.dispose()

    assert sorted(response.status_code for response in responses) == [201, 409]
    assert _available_seats(db_session, event.id) == 0
    bookings = list(db_session.scalars(select(Booking).where(Booking.event_id == event.id)))
    assert len(bookings) == 1
    assert sum(booking.tickets for booking in bookings) == 1


def test_failed_booking_insert_rolls_back_the_seat_decrement(
    db_session: Session, event_factory
):
    event = event_factory(seats_available=5)
    repository = BookingRepository()
    repository.decrement_seats_if_available(
        db_session,
        event.id,
        tickets=2,
        now=datetime.now(timezone.utc),
    )
    invalid_booking = Booking(
        user_id=999999,
        event_id=event.id,
        tickets=2,
        unit_price_snapshot=Decimal("25.00"),
        total_price=Decimal("50.00"),
        booked_at=datetime.now(timezone.utc),
        status=BookingStatus.CONFIRMED,
    )

    with pytest.raises(IntegrityError):
        repository.create(db_session, invalid_booking)

    db_session.refresh(event)
    assert event.seats_available == 5
