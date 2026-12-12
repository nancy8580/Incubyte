from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Event, EventCategory
from app.security import create_access_token

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


def _headers(user_id: int) -> dict[str, str]:
    token = create_access_token(user_id, TEST_SECRET_KEY)
    return {"Authorization": f"Bearer {token}"}


def _event_payload(**overrides: object) -> dict[str, object]:
    starts_at = datetime.now(timezone.utc) + timedelta(days=10)
    values: dict[str, object] = {
        "event_code": "EVT-100",
        "name": "Craft Conference",
        "venue": "Main Hall",
        "category": "conference",
        "starts_at": starts_at.isoformat(),
        "ticket_price": "125.50",
        "seats_available": 60,
    }
    values.update(overrides)
    return values


def test_all_event_endpoints_require_authentication(client):
    responses = [
        client.get("/api/events"),
        client.post("/api/events", json=_event_payload()),
        client.put("/api/events/1", json=_event_payload()),
        client.delete("/api/events/1"),
    ]

    assert [response.status_code for response in responses] == [401, 401, 401, 401]


def test_admin_can_create_event(client, admin_factory):
    admin = admin_factory()

    response = client.post(
        "/api/events", json=_event_payload(), headers=_headers(admin.id)
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "EVT-100"
    assert response.json()["ticket_price"] == "125.50"


def test_non_admin_cannot_create_update_or_delete_events(client, user_factory, admin_factory):
    admin = admin_factory()
    user = user_factory()
    created = client.post(
        "/api/events", json=_event_payload(), headers=_headers(admin.id)
    )
    event_id = created.json()["id"]

    responses = [
        client.post("/api/events", json=_event_payload(event_code="EVT-101"), headers=_headers(user.id)),
        client.put(f"/api/events/{event_id}", json=_event_payload(), headers=_headers(user.id)),
        client.delete(f"/api/events/{event_id}", headers=_headers(user.id)),
    ]

    assert [response.status_code for response in responses] == [403, 403, 403]


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"ticket_price": "-0.01"},
        {"seats_available": -1},
        {"category": "festival"},
        {"name": "   "},
        {"venue": "\t"},
    ],
)
def test_create_rejects_invalid_event_fields(client, admin_factory, invalid_fields):
    admin = admin_factory()

    response = client.post(
        "/api/events",
        json=_event_payload(**invalid_fields),
        headers=_headers(admin.id),
    )

    assert response.status_code == 422


def test_create_rejects_naive_event_datetime(client, admin_factory):
    admin = admin_factory()

    response = client.post(
        "/api/events",
        json=_event_payload(starts_at="2030-01-01T12:00:00"),
        headers=_headers(admin.id),
    )

    assert response.status_code == 422


def test_duplicate_event_code_on_create_returns_clear_conflict(client, admin_factory):
    admin = admin_factory()
    headers = _headers(admin.id)
    client.post("/api/events", json=_event_payload(), headers=headers)

    response = client.post(
        "/api/events",
        json=_event_payload(name="Second event"),
        headers=headers,
    )

    assert response.status_code == 409
    assert "event code" in response.json()["detail"].lower()


def test_duplicate_event_code_on_update_returns_clear_conflict(client, admin_factory):
    admin = admin_factory()
    headers = _headers(admin.id)
    first = client.post("/api/events", json=_event_payload(), headers=headers).json()
    second = client.post(
        "/api/events",
        json=_event_payload(event_code="EVT-200", name="Other event"),
        headers=headers,
    ).json()

    response = client.put(
        f"/api/events/{second['id']}",
        json=_event_payload(event_code=first["event_code"], name="Changed"),
        headers=headers,
    )

    assert response.status_code == 409
    assert "event code" in response.json()["detail"].lower()
    unchanged = client.get("/api/events", headers=headers).json()
    assert next(item for item in unchanged if item["id"] == second["id"])["name"] == "Other event"


def test_admin_can_update_event(client, admin_factory):
    admin = admin_factory()
    headers = _headers(admin.id)
    created = client.post("/api/events", json=_event_payload(), headers=headers).json()

    response = client.put(
        f"/api/events/{created['id']}",
        json=_event_payload(name="Updated conference", ticket_price="150.00"),
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated conference"
    assert response.json()["ticket_price"] == "150.00"


def test_authenticated_event_list_contains_only_upcoming_sorted_events(
    client, admin_factory, user_factory
):
    admin = admin_factory()
    user = user_factory()
    headers = _headers(admin.id)
    now = datetime.now(timezone.utc)
    client.post(
        "/api/events",
        json=_event_payload(event_code="EVT-LATE", starts_at=(now + timedelta(days=3)).isoformat()),
        headers=headers,
    )
    client.post(
        "/api/events",
        json=_event_payload(event_code="EVT-EARLY", starts_at=(now + timedelta(days=1)).isoformat()),
        headers=headers,
    )
    client.post(
        "/api/events",
        json=_event_payload(event_code="EVT-PAST", starts_at=(now - timedelta(days=1)).isoformat()),
        headers=headers,
    )

    response = client.get("/api/events", headers=_headers(user.id))

    assert response.status_code == 200
    assert [event["event_code"] for event in response.json()] == ["EVT-EARLY", "EVT-LATE"]


def test_event_code_can_remain_unchanged_during_update(client, admin_factory):
    admin = admin_factory()
    headers = _headers(admin.id)
    created = client.post("/api/events", json=_event_payload(), headers=headers).json()

    response = client.put(
        f"/api/events/{created['id']}",
        json=_event_payload(name="Renamed, same code"),
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["event_code"] == "EVT-100"


def test_update_and_delete_unknown_event_return_404(client, admin_factory):
    admin = admin_factory()
    headers = _headers(admin.id)

    update_response = client.put(
        "/api/events/99999", json=_event_payload(), headers=headers
    )
    delete_response = client.delete("/api/events/99999", headers=headers)

    assert update_response.status_code == 404
    assert delete_response.status_code == 404


def test_admin_can_delete_event_without_bookings(client, admin_factory):
    admin = admin_factory()
    headers = _headers(admin.id)
    created = client.post("/api/events", json=_event_payload(), headers=headers).json()

    response = client.delete(f"/api/events/{created['id']}", headers=headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=headers).json() == []


def test_event_with_booking_cannot_be_deleted_and_history_is_preserved(
    client, admin_factory, user_factory, db_session: Session
):
    admin = admin_factory()
    user = user_factory()
    headers = _headers(admin.id)
    event_payload = _event_payload()
    created = client.post("/api/events", json=event_payload, headers=headers).json()
    db_session.add(
        Booking(
            user_id=user.id,
            event_id=created["id"],
            tickets=2,
            unit_price_snapshot=Decimal("125.50"),
            total_price=Decimal("251.00"),
            booked_at=datetime.now(timezone.utc),
            status=BookingStatus.CANCELLED,
        )
    )
    db_session.commit()

    response = client.delete(f"/api/events/{created['id']}", headers=headers)

    assert response.status_code == 409
    assert "booking" in response.json()["detail"].lower()
    assert db_session.get(Event, created["id"]) is not None
    booking = db_session.scalar(select(Booking).where(Booking.event_id == created["id"]))
    assert booking is not None
