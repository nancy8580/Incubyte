from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Event, User
from app.security import create_access_token

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


def _headers(user: User) -> dict[str, str]:
    token = create_access_token(user.id, TEST_SECRET_KEY)
    return {"Authorization": f"Bearer {token}"}


def _booking(
    session: Session,
    user: User,
    event: Event,
    booked_at: datetime,
) -> Booking:
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=1,
        unit_price_snapshot=Decimal("25.00"),
        total_price=Decimal("25.00"),
        booked_at=booked_at,
        status=BookingStatus.CONFIRMED,
    )
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return booking


def test_my_bookings_requires_authentication(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_my_bookings_returns_only_owner_records_newest_first(
    client, db_session: Session, user_factory, event_factory
):
    owner = user_factory()
    other_user = user_factory()
    first_event = event_factory(
        event_code="MY-BOOKING-1", name="First Gathering", venue="Old Hall"
    )
    second_event = event_factory(
        event_code="MY-BOOKING-2", name="Latest Gathering", venue="River Hall"
    )
    other_event = event_factory(event_code="OTHER-BOOKING")
    now = datetime.now(timezone.utc)
    oldest = _booking(db_session, owner, first_event, now - timedelta(days=2))
    newest = _booking(db_session, owner, second_event, now - timedelta(hours=1))
    _booking(db_session, other_user, other_event, now)

    response = client.get("/api/bookings/me", headers=_headers(owner))

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [newest.id, oldest.id]
    assert {item["user_id"] for item in response.json()} == {owner.id}
    assert response.json()[0]["event_name"] == "Latest Gathering"
    assert response.json()[0]["event_venue"] == "River Hall"
    returned_start = datetime.fromisoformat(
        response.json()[0]["event_starts_at"].replace("Z", "+00:00")
    )
    assert returned_start == second_event.starts_at


def test_my_bookings_returns_empty_list_for_user_without_bookings(client, user_factory):
    user = user_factory()

    response = client.get("/api/bookings/me", headers=_headers(user))

    assert response.status_code == 200
    assert response.json() == []
