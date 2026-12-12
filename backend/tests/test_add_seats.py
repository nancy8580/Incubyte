from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.models import Event, EventCategory
from app.security import create_access_token


def _headers(user_id: int) -> dict[str, str]:
    token = create_access_token(user_id, "test-only-secret-key-for-auth-tests-123456")
    return {"Authorization": f"Bearer {token}"}


def _create_event(session, seats: int = 4) -> Event:
    event = Event(
        event_code="ADD-SEATS",
        name="Seats event",
        venue="Main Hall",
        category=EventCategory.CONFERENCE,
        starts_at=datetime.now(timezone.utc) + timedelta(days=2),
        ticket_price=Decimal("20.00"),
        seats_available=seats,
    )
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def test_admin_can_add_seats(client, db_session, admin_factory):
    admin = admin_factory()
    event = _create_event(db_session)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": 7},
        headers=_headers(admin.id),
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 11
    db_session.refresh(event)
    assert event.seats_available == 11


def test_adding_seats_requires_admin(client, db_session, user_factory):
    user = user_factory()
    event = _create_event(db_session)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": 1},
        headers=_headers(user.id),
    )

    assert response.status_code == 403
    db_session.refresh(event)
    assert event.seats_available == 4


@pytest.mark.parametrize("seats", [0, -1, 1.5, "2", True])
def test_add_seats_rejects_non_positive_or_non_integer_values(
    client, db_session, admin_factory, seats
):
    admin = admin_factory()
    event = _create_event(db_session)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": seats},
        headers=_headers(admin.id),
    )

    assert response.status_code == 422
    unchanged = db_session.scalar(select(Event).where(Event.id == event.id))
    assert unchanged.seats_available == 4


def test_add_seats_rejects_missing_event(client, admin_factory):
    admin = admin_factory()

    response = client.post(
        "/api/events/999/add-seats",
        json={"seats": 3},
        headers=_headers(admin.id),
    )

    assert response.status_code == 404


def test_add_seats_requires_authentication(client):
    response = client.post("/api/events/1/add-seats", json={"seats": 1})

    assert response.status_code == 401
