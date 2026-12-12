from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking, Event, User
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
