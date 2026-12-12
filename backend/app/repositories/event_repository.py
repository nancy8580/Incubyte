"""Database queries and transactions for events."""

from datetime import datetime

from sqlalchemy import exists, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Booking, Event
from app.schemas.events import EventSearchParams


class EventRepository:
    """Read and persist event rows without applying business policy."""

    @staticmethod
    def list_upcoming(session: Session, now: datetime) -> list[Event]:
        """Return events strictly after now in chronological order."""
        statement = select(Event).where(Event.starts_at > now).order_by(Event.starts_at.asc())
        return list(session.scalars(statement).all())

    @staticmethod
    def search_upcoming(
        session: Session,
        filters: EventSearchParams,
        now: datetime,
    ) -> list[Event]:
        """Add bound SQL predicates for each supplied search filter."""
        statement = select(Event).where(Event.starts_at > now)
        if filters.name is not None:
            statement = statement.where(
                func.lower(Event.name).contains(filters.name.lower(), autoescape=True)
            )
        if filters.venue is not None:
            statement = statement.where(
                func.lower(Event.venue).contains(filters.venue.lower(), autoescape=True)
            )
        if filters.category is not None:
            statement = statement.where(Event.category == filters.category)
        if filters.from_datetime is not None:
            statement = statement.where(Event.starts_at >= filters.from_datetime)
        if filters.to_datetime is not None:
            statement = statement.where(Event.starts_at <= filters.to_datetime)
        if filters.min_price is not None:
            statement = statement.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            statement = statement.where(Event.ticket_price <= filters.max_price)
        statement = statement.order_by(Event.starts_at.asc())
        return list(session.scalars(statement).all())

    @staticmethod
    def get_by_id(session: Session, event_id: int) -> Event | None:
        """Load one event by its primary key."""
        return session.get(Event, event_id)

    @staticmethod
    def get_by_code(session: Session, event_code: str) -> Event | None:
        """Find an event by its normalized, unique code."""
        return session.scalar(select(Event).where(Event.event_code == event_code))

    @staticmethod
    def has_bookings(session: Session, event_id: int) -> bool:
        """Check for any booking, including cancelled history."""
        statement = select(exists().where(Booking.event_id == event_id))
        return bool(session.scalar(statement))

    @staticmethod
    def create(session: Session, event: Event) -> Event:
        """Insert and commit an event, leaving integrity mapping to service."""
        session.add(event)
        try:
            session.commit()
            session.refresh(event)
        except IntegrityError:
            session.rollback()
            raise
        return event

    @staticmethod
    def update(session: Session, event: Event) -> Event:
        """Commit changes to a previously loaded event."""
        try:
            session.commit()
            session.refresh(event)
        except IntegrityError:
            session.rollback()
            raise
        return event

    @staticmethod
    def delete(session: Session, event: Event) -> None:
        """Delete one event while relying on FK restrictions as a final guard."""
        session.delete(event)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise

    @staticmethod
    def add_seats(session: Session, event_id: int, seats: int) -> Event | None:
        """Atomically increase capacity and return the updated event."""
        statement = (
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
        )
        result = session.execute(statement)
        if result.rowcount != 1:
            session.rollback()
            return None
        event = session.get(Event, event_id)
        if event is None:
            session.rollback()
            return None
        session.commit()
        session.refresh(event)
        return event
