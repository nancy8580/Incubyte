from datetime import datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

from app.models import Booking, BookingStatus, Event, EventCategory, User, UserRole


def test_event_has_exact_price_utc_start_and_constrained_category(db_session):
    event = Event(
        event_code="EVT-001",
        name="Python Summit",
        venue="Hall A",
        category=EventCategory.CONFERENCE,
        starts_at=datetime(2027, 1, 1, 10, tzinfo=timezone.utc),
        ticket_price=Decimal("1250.25"),
        seats_available=20,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    assert event.ticket_price == Decimal("1250.25")
    assert event.starts_at.utcoffset().total_seconds() == 0


def test_event_code_is_unique(db_session, event_factory):
    event_factory(event_code="DUPLICATE")
    db_session.add(
        Event(
            event_code="DUPLICATE",
            name="Second event",
            venue="Second Hall",
            category=EventCategory.CONCERT,
            starts_at=datetime(2027, 1, 1, 10, tzinfo=timezone.utc),
            ticket_price=Decimal("25.00"),
            seats_available=10,
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_booking_keeps_exact_price_snapshot_and_status(
    db_session, user_factory, event_factory
):
    user = user_factory()
    event = event_factory(ticket_price=Decimal("99.95"))
    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=2,
        unit_price_snapshot=Decimal("99.95"),
        total_price=Decimal("199.90"),
        booked_at=datetime(2026, 12, 12, 10, tzinfo=timezone.utc),
        status=BookingStatus.CONFIRMED,
    )
    db_session.add(booking)
    db_session.commit()
    db_session.refresh(booking)

    assert booking.unit_price_snapshot == Decimal("99.95")
    assert booking.total_price == Decimal("199.90")
    assert booking.status is BookingStatus.CONFIRMED
    assert booking.booked_at.utcoffset().total_seconds() == 0


def test_booking_rejects_zero_tickets(db_session, user_factory, event_factory):
    user = user_factory()
    event = event_factory()
    db_session.add(
        Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=0,
            unit_price_snapshot=Decimal("25.00"),
            total_price=Decimal("0.00"),
            booked_at=datetime.now(timezone.utc),
            status=BookingStatus.CONFIRMED,
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_database_rejects_unknown_event_category(db_session, event_factory):
    with pytest.raises(IntegrityError):
        event_factory(category="festival")


def test_database_restricts_deleting_event_with_booking(
    db_session, user_factory, event_factory
):
    user = user_factory()
    event = event_factory()
    db_session.add(
        Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=1,
            unit_price_snapshot=Decimal("25.00"),
            total_price=Decimal("25.00"),
            booked_at=datetime.now(timezone.utc),
            status=BookingStatus.CONFIRMED,
        )
    )
    db_session.commit()

    with pytest.raises(IntegrityError):
        db_session.execute(delete(Event).where(Event.id == event.id))
        db_session.commit()


def test_user_and_admin_factory_assign_roles(user_factory, admin_factory):
    assert user_factory().role is UserRole.USER
    assert admin_factory().role is UserRole.ADMIN
