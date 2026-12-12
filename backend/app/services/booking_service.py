"""Booking use case and ticket availability rules."""

from datetime import datetime, timezone

from app.domain.exceptions import (
    EventAlreadyStartedError,
    BookingAlreadyCancelledError,
    BookingEventStartedError,
    BookingNotFoundError,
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
        """Atomically claim seats, then persist their price snapshot and booking."""
        booked_at = datetime.now(timezone.utc)
        affected_rows = self.booking_repository.decrement_seats_if_available(
            session,
            event_id,
            tickets,
            booked_at,
        )
        if affected_rows != 1:
            self._raise_reservation_failure(session, event_id, tickets, booked_at)

        unit_price = self.booking_repository.get_current_ticket_price(session, event_id)
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            unit_price_snapshot=unit_price,
            total_price=unit_price * tickets,
            booked_at=booked_at,
            status=BookingStatus.CONFIRMED,
        )
        return self.booking_repository.create(session, booking)

    def list_for_user(self, session: Session, user_id: int) -> list[Booking]:
        """List the authenticated user's bookings newest first."""
        return self.booking_repository.list_for_user(session, user_id)

    def cancel(self, session: Session, booking_id: int, user_id: int) -> Booking:
        """Cancel an owned future booking and atomically return its seats."""
        now = datetime.now(timezone.utc)
        booking = self.booking_repository.cancel_if_eligible(
            session,
            booking_id,
            user_id,
            now,
        )
        if booking is not None:
            return booking

        owned_booking = self.booking_repository.get_for_user(session, booking_id, user_id)
        if owned_booking is None:
            raise BookingNotFoundError("Booking not found")
        if owned_booking.status is BookingStatus.CANCELLED:
            raise BookingAlreadyCancelledError("Booking has already been cancelled")

        event = self.event_repository.get_by_id(session, owned_booking.event_id)
        if event is None:
            raise BookingNotFoundError("Booking not found")
        if event.starts_at <= now:
            raise BookingEventStartedError("Cannot cancel a booking after its event has started")
        raise BookingAlreadyCancelledError("Booking is no longer eligible for cancellation")

    def _raise_reservation_failure(
        self,
        session: Session,
        event_id: int,
        tickets: int,
        now: datetime,
    ) -> None:
        """Explain a zero-row conditional update using the current event state."""
        event = self.event_repository.get_by_id(session, event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        if event.starts_at <= now:
            raise EventAlreadyStartedError(
                "This event is in the past or has already started and cannot be booked"
            )
        raise InsufficientSeatsError(
            f"Only {event.seats_available} tickets are currently available; "
            f"cannot book {tickets}"
        )
