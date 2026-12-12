from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.models import EventCategory, User
from app.security import create_access_token

TEST_SECRET_KEY = "test-only-secret-key-for-auth-tests-123456"


def _headers(user: User) -> dict[str, str]:
    token = create_access_token(user.id, TEST_SECRET_KEY)
    return {"Authorization": f"Bearer {token}"}


def _start_in(days: int) -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=days)


def _codes(response) -> set[str]:
    assert response.status_code == 200
    return {event["event_code"] for event in response.json()}


def test_name_filter_is_partial_and_case_insensitive(client, user_factory, event_factory):
    user = user_factory()
    event_factory(event_code="JAZZ-1", name="Summer Jazz Gala")
    event_factory(event_code="JAZZ-2", name="jAzZ in the Park")
    event_factory(event_code="TECH-1", name="Summer Technology Forum")

    response = client.get(
        "/api/events/search", params={"name": "JaZz"}, headers=_headers(user)
    )

    assert _codes(response) == {"JAZZ-1", "JAZZ-2"}


def test_venue_filter_is_partial_and_case_insensitive(client, user_factory, event_factory):
    user = user_factory()
    event_factory(event_code="VENUE-1", venue="Grand Opera House")
    event_factory(event_code="VENUE-2", venue="opera hall")
    event_factory(event_code="VENUE-3", venue="City Stadium")

    response = client.get(
        "/api/events/search", params={"venue": "OpErA"}, headers=_headers(user)
    )

    assert _codes(response) == {"VENUE-1", "VENUE-2"}


def test_category_filter_matches_exact_category(client, user_factory, event_factory):
    user = user_factory()
    event_factory(event_code="CAT-1", category=EventCategory.CONCERT)
    event_factory(event_code="CAT-2", category=EventCategory.CONFERENCE)

    response = client.get(
        "/api/events/search", params={"category": "conference"}, headers=_headers(user)
    )

    assert _codes(response) == {"CAT-2"}


def test_from_filter_includes_events_at_or_after_lower_bound(client, user_factory, event_factory):
    user = user_factory()
    boundary = _start_in(4)
    event_factory(event_code="FROM-OLD", starts_at=_start_in(2))
    event_factory(event_code="FROM-BOUNDARY", starts_at=boundary)
    event_factory(event_code="FROM-NEW", starts_at=_start_in(6))

    response = client.get(
        "/api/events/search", params={"from": boundary.isoformat()}, headers=_headers(user)
    )

    assert _codes(response) == {"FROM-BOUNDARY", "FROM-NEW"}


def test_to_filter_includes_events_at_or_before_upper_bound(client, user_factory, event_factory):
    user = user_factory()
    boundary = _start_in(4)
    event_factory(event_code="TO-EARLY", starts_at=_start_in(2))
    event_factory(event_code="TO-BOUNDARY", starts_at=boundary)
    event_factory(event_code="TO-LATE", starts_at=_start_in(6))

    response = client.get(
        "/api/events/search", params={"to": boundary.isoformat()}, headers=_headers(user)
    )

    assert _codes(response) == {"TO-EARLY", "TO-BOUNDARY"}


def test_min_price_filter_includes_events_at_or_above_minimum(client, user_factory, event_factory):
    user = user_factory()
    event_factory(event_code="MIN-LOW", ticket_price=Decimal("10.00"))
    event_factory(event_code="MIN-BOUNDARY", ticket_price=Decimal("25.00"))
    event_factory(event_code="MIN-HIGH", ticket_price=Decimal("50.00"))

    response = client.get(
        "/api/events/search", params={"min_price": "25.00"}, headers=_headers(user)
    )

    assert _codes(response) == {"MIN-BOUNDARY", "MIN-HIGH"}


def test_max_price_filter_includes_events_at_or_below_maximum(client, user_factory, event_factory):
    user = user_factory()
    event_factory(event_code="MAX-LOW", ticket_price=Decimal("10.00"))
    event_factory(event_code="MAX-BOUNDARY", ticket_price=Decimal("25.00"))
    event_factory(event_code="MAX-HIGH", ticket_price=Decimal("50.00"))

    response = client.get(
        "/api/events/search", params={"max_price": "25.00"}, headers=_headers(user)
    )

    assert _codes(response) == {"MAX-LOW", "MAX-BOUNDARY"}


def test_date_range_filters_events_between_inclusive_bounds(client, user_factory, event_factory):
    user = user_factory()
    lower = _start_in(2)
    upper = _start_in(5)
    event_factory(event_code="RANGE-BEFORE", starts_at=_start_in(1))
    event_factory(event_code="RANGE-IN", starts_at=_start_in(3))
    event_factory(event_code="RANGE-AFTER", starts_at=_start_in(6))

    response = client.get(
        "/api/events/search",
        params={"from": lower.isoformat(), "to": upper.isoformat()},
        headers=_headers(user),
    )

    assert _codes(response) == {"RANGE-IN"}


def test_multiple_filters_combine_with_and_semantics(client, user_factory, event_factory):
    user = user_factory()
    start = _start_in(3)
    event_factory(
        event_code="COMBO-MATCH",
        name="Jazz in the East Hall",
        venue="East Hall",
        category=EventCategory.CONCERT,
        starts_at=start,
        ticket_price=Decimal("40.00"),
    )
    event_factory(
        event_code="COMBO-WRONG-CATEGORY",
        name="Jazz in the East Hall",
        venue="East Hall",
        category=EventCategory.THEATRE,
        starts_at=start,
        ticket_price=Decimal("40.00"),
    )
    event_factory(
        event_code="COMBO-WRONG-PRICE",
        name="Jazz in the East Hall",
        venue="East Hall",
        category=EventCategory.CONCERT,
        starts_at=start,
        ticket_price=Decimal("60.00"),
    )
    event_factory(
        event_code="COMBO-WRONG-DATE",
        name="Jazz in the East Hall",
        venue="East Hall",
        category=EventCategory.CONCERT,
        starts_at=_start_in(8),
        ticket_price=Decimal("40.00"),
    )

    response = client.get(
        "/api/events/search",
        params={
            "name": "jAzZ",
            "venue": "east",
            "category": "concert",
            "from": _start_in(2).isoformat(),
            "to": _start_in(4).isoformat(),
            "min_price": "35",
            "max_price": "45",
        },
        headers=_headers(user),
    )

    assert _codes(response) == {"COMBO-MATCH"}


@pytest.mark.parametrize(
    "params",
    [
        {"min_price": "20", "max_price": "10"},
        {"from": "2030-05-02T00:00:00Z", "to": "2030-05-01T00:00:00Z"},
    ],
)
def test_search_rejects_inverted_ranges(client, user_factory, params):
    user = user_factory()

    response = client.get(
        "/api/events/search", params=params, headers=_headers(user)
    )

    assert response.status_code == 422


def test_search_requires_authentication(client):
    response = client.get("/api/events/search", params={"name": "jazz"})

    assert response.status_code == 401
