"""Persistence operations for ticket bookings."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.models import Booking, BookingStatus, Event


class BookingRepository:
    """Persist booking records and their associated event seat change."""

    @staticmethod
    def list_for_user(session: Session, user_id: int) -> list[Booking]:
        """Return one user's bookings newest first with a stable tie-break."""
        statement = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(session.scalars(statement).all())

    @staticmethod
    def get_for_user(session: Session, booking_id: int, user_id: int) -> Booking | None:
        """Load a booking only when it belongs to the requesting user."""
        statement = select(Booking).where(
            Booking.id == booking_id,
            Booking.user_id == user_id,
        )
        return session.scalar(statement)

    @staticmethod
    def cancel_if_eligible(
        session: Session,
        booking_id: int,
        user_id: int,
        now: datetime,
    ) -> Booking | None:
        """Transition one eligible booking and return its seats atomically."""
        statement = (
            update(Booking)
            .where(
                Booking.id == booking_id,
                Booking.user_id == user_id,
                Booking.status == BookingStatus.CONFIRMED,
                Booking.event.has(Event.starts_at > now),
            )
            .values(status=BookingStatus.CANCELLED)
        )
        try:
            result = session.execute(statement)
            if result.rowcount != 1:
                return None

            booking = session.scalar(select(Booking).where(Booking.id == booking_id))
            if booking is None:
                session.rollback()
                raise RuntimeError("Updated booking disappeared before seat restoration")

            restore_seats = (
                update(Event)
                .where(Event.id == booking.event_id)
                .values(seats_available=Event.seats_available + booking.tickets)
            )
            seat_result = session.execute(restore_seats)
            if seat_result.rowcount != 1:
                session.rollback()
                raise RuntimeError("Booking event disappeared before seat restoration")

            session.commit()
            session.refresh(booking)
        except SQLAlchemyError:
            session.rollback()
            raise
        return booking

    @staticmethod
    def decrement_seats_if_available(
        session: Session,
        event_id: int,
        tickets: int,
        now: datetime,
    ) -> int:
        """Atomically claim seats only while enough remain before event start."""
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.seats_available >= tickets,
                Event.starts_at > now,
            )
            .values(seats_available=Event.seats_available - tickets)
        )
        result = session.execute(statement)
        return result.rowcount

    @staticmethod
    def get_current_ticket_price(session: Session, event_id: int) -> Decimal:
        """Read the price while the conditional update holds its write lock."""
        statement = select(Event.ticket_price).where(Event.id == event_id)
        return session.scalar(statement)

    @staticmethod
    def create(session: Session, booking: Booking) -> Booking:
        """Commit the booking and any pending seat decrement together."""
        session.add(booking)
        try:
            session.commit()
            session.refresh(booking)
        except SQLAlchemyError:
            session.rollback()
            raise
        return booking
