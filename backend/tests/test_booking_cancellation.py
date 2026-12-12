from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event as sqlalchemy_event
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.main import create_app
from app.models import Booking, BookingStatus, Event, User
from app.security import create_access_token

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


def _headers(user: User) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {create_access_token(user.id, TEST_SECRET_KEY)}"
    }


def _seed_booking(
    session: Session,
    user: User,
    event: Event,
    tickets: int = 2,
    status: BookingStatus = BookingStatus.CONFIRMED,
) -> Booking:
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=tickets,
        unit_price_snapshot=Decimal("25.00"),
        total_price=Decimal("25.00") * tickets,
        booked_at=datetime.now(timezone.utc) - timedelta(hours=1),
        status=status,
    )
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return booking


def _seats(session: Session, event_id: int) -> int:
    return session.scalar(select(Event.seats_available).where(Event.id == event_id))


def test_booking_owner_can_cancel_and_get_seats_back(
    client, db_session: Session, user_factory, event_factory
):
    user = user_factory()
    event = event_factory(
        starts_at=datetime.now(timezone.utc) + timedelta(days=2),
        seats_available=8,
    )
    booking = _seed_booking(db_session, user, event)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel", headers=_headers(user)
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert _seats(db_session, event.id) == 10
    db_session.refresh(booking)
    assert booking.status is BookingStatus.CANCELLED


def test_other_user_gets_not_found_and_booking_is_unchanged(
    client, db_session: Session, user_factory, event_factory
):
    owner = user_factory()
    other_user = user_factory()
    event = event_factory(
        starts_at=datetime.now(timezone.utc) + timedelta(days=2),
        seats_available=8,
    )
    booking = _seed_booking(db_session, owner, event)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel", headers=_headers(other_user)
    )

    assert response.status_code == 404
    assert _seats(db_session, event.id) == 8
    db_session.refresh(booking)
    assert booking.status is BookingStatus.CONFIRMED


def test_missing_booking_returns_not_found(client, user_factory):
    user = user_factory()

    response = client.post("/api/bookings/99999/cancel", headers=_headers(user))

    assert response.status_code == 404


def test_cancellation_after_event_start_is_rejected_without_restoring_seats(
    client, db_session: Session, user_factory, event_factory
):
    user = user_factory()
    event = event_factory(
        starts_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        seats_available=8,
    )
    booking = _seed_booking(db_session, user, event)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel", headers=_headers(user)
    )

    assert response.status_code == 409
    assert _seats(db_session, event.id) == 8
    db_session.refresh(booking)
    assert booking.status is BookingStatus.CONFIRMED


def test_booking_cannot_be_cancelled_twice_or_restore_seats_twice(
    client, db_session: Session, user_factory, event_factory
):
    user = user_factory()
    event = event_factory(
        starts_at=datetime.now(timezone.utc) + timedelta(days=2),
        seats_available=8,
    )
    booking = _seed_booking(db_session, user, event)
    url = f"/api/bookings/{booking.id}/cancel"

    first = client.post(url, headers=_headers(user))
    second = client.post(url, headers=_headers(user))

    assert first.status_code == 200
    assert second.status_code == 409
    assert _seats(db_session, event.id) == 10


def test_cancellation_requires_authentication(client):
    response = client.post("/api/bookings/1/cancel")

    assert response.status_code == 401


def test_concurrent_cancellations_restore_seats_once(
    test_database_url, db_session: Session, user_factory, event_factory
):
    user = user_factory()
    event = event_factory(
        starts_at=datetime.now(timezone.utc) + timedelta(days=2),
        seats_available=8,
    )
    booking = _seed_booking(db_session, user, event)
    headers = _headers(user)
    db_session.commit()

    first_app = create_app(
        Settings(database_url=test_database_url, secret_key=TEST_SECRET_KEY)
    )
    second_app = create_app(
        Settings(database_url=test_database_url, secret_key=TEST_SECRET_KEY)
    )
    update_barrier = Barrier(2)

    def wait_before_booking_update(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("UPDATE BOOKINGS"):
            update_barrier.wait(timeout=5)

    sqlalchemy_event.listen(first_app.state.engine, "before_cursor_execute", wait_before_booking_update)
    sqlalchemy_event.listen(second_app.state.engine, "before_cursor_execute", wait_before_booking_update)
    url = f"/api/bookings/{booking.id}/cancel"

    try:
        with (
            TestClient(first_app, raise_server_exceptions=False) as first_client,
            TestClient(second_app, raise_server_exceptions=False) as second_client,
        ):
            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(first_client.post, url, headers=headers)
                second = pool.submit(second_client.post, url, headers=headers)
                responses = [first.result(timeout=10), second.result(timeout=10)]
    finally:
        first_app.state.engine.dispose()
        second_app.state.engine.dispose()

    assert sorted(response.status_code for response in responses) == [200, 409]
    assert _seats(db_session, event.id) == 10
    db_session.refresh(booking)
    assert booking.status is BookingStatus.CANCELLED
