"""Persistence operations for ticket bookings."""

from sqlalchemy.orm import Session

from app.models import Booking


class BookingRepository:
    """Persist booking records and their associated event seat change."""

    @staticmethod
    def create(session: Session, booking: Booking) -> Booking:
        """Commit the booking and any pending seat decrement together."""
        session.add(booking)
        session.commit()
        session.refresh(booking)
        return booking
