"""Booking use case and ticket availability rules."""

from datetime import datetime, timezone

from app.domain.exceptions import (
    EventAlreadyStartedError,
    EventNotFoundError,
    InsufficientSeatsError,
)
from app.models import Booking, BookingStatus
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from sqlalchemy.orm import Session


class BookingService:
    """Create bookings while applying ticket-count and availability rules."""

    def __init__(
        self,
        event_repository: type[EventRepository] = EventRepository,
        booking_repository: type[BookingRepository] = BookingRepository,
    ) -> None:
        """Accept repositories so data access can be substituted in tests."""
        self.event_repository = event_repository
        self.booking_repository = booking_repository

    def book(self, session: Session, event_id: int, user_id: int, tickets: int) -> Booking:
        """Decrease available seats and persist one confirmed booking."""
        event = self.event_repository.get_by_id(session, event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        if event.starts_at <= datetime.now(timezone.utc):
            raise EventAlreadyStartedError(
                "This event is in the past or has already started and cannot be booked"
            )
        if tickets > event.seats_available:
            raise InsufficientSeatsError(
                f"Only {event.seats_available} tickets are currently available"
            )

        unit_price = event.ticket_price
        event.seats_available -= tickets
        booking = Booking(
            user_id=user_id,
            event_id=event.id,
            tickets=tickets,
            unit_price_snapshot=unit_price,
            total_price=unit_price * tickets,
            booked_at=datetime.now(timezone.utc),
            status=BookingStatus.CONFIRMED,
        )
        return self.booking_repository.create(session, booking)
