"""Event use cases and event-specific business rules."""

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.exceptions import (
    DuplicateEventCodeError,
    EventHasBookingsError,
    EventNotFoundError,
)
from app.models import Event
from app.repositories.event_repository import EventRepository
from app.schemas.events import EventCreateRequest, EventSearchParams, EventUpdateRequest


class EventService:
    """Coordinate event persistence and enforce event lifecycle rules."""

    def __init__(self, event_repository: type[EventRepository] = EventRepository) -> None:
        """Accept a repository class so persistence can be substituted in tests."""
        self.event_repository = event_repository

    def list_upcoming(self, session: Session) -> list[Event]:
        """List only events whose start instant is strictly in the future."""
        return self.event_repository.list_upcoming(session, datetime.now(timezone.utc))

    def search_upcoming(
        self,
        session: Session,
        filters: EventSearchParams,
    ) -> list[Event]:
        """Search future events with validated optional filters."""
        return self.event_repository.search_upcoming(
            session,
            filters,
            datetime.now(timezone.utc),
        )

    def create(self, session: Session, payload: EventCreateRequest) -> Event:
        """Create an event and translate uniqueness conflicts to a domain error."""
        event_code = payload.event_code.strip()
        if self.event_repository.get_by_code(session, event_code) is not None:
            raise DuplicateEventCodeError("An event with this event code already exists")
        event = self._apply_payload(Event(), payload)
        try:
            return self.event_repository.create(session, event)
        except IntegrityError as error:
            raise DuplicateEventCodeError(
                "An event with this event code already exists"
            ) from error

    def update(
        self,
        session: Session,
        event_id: int,
        payload: EventUpdateRequest,
    ) -> Event:
        """Replace event details, allowing its current code to remain unchanged."""
        event = self.event_repository.get_by_id(session, event_id)
        if event is None:
            raise EventNotFoundError("Event not found")

        event_code = payload.event_code.strip()
        existing = self.event_repository.get_by_code(session, event_code)
        if existing is not None and existing.id != event.id:
            raise DuplicateEventCodeError("An event with this event code already exists")

        self._apply_payload(event, payload)
        try:
            return self.event_repository.update(session, event)
        except IntegrityError as error:
            raise DuplicateEventCodeError(
                "An event with this event code already exists"
            ) from error

    def delete(self, session: Session, event_id: int) -> None:
        """Delete only events without booking history."""
        event = self.event_repository.get_by_id(session, event_id)
        if event is None:
            raise EventNotFoundError("Event not found")
        if self.event_repository.has_bookings(session, event_id):
            raise EventHasBookingsError(
                "Cannot delete an event that has booking history"
            )
        try:
            self.event_repository.delete(session, event)
        except IntegrityError as error:
            # The FK catches a booking committed after the history check.
            raise EventHasBookingsError(
                "Cannot delete an event that has booking history"
            ) from error

    def add_seats(self, session: Session, event_id: int, seats: int) -> Event:
        """Increase event capacity or report that the event does not exist."""
        event = self.event_repository.add_seats(session, event_id, seats)
        if event is None:
            raise EventNotFoundError("Event not found")
        return event

    @staticmethod
    def _apply_payload(event: Event, payload: EventCreateRequest | EventUpdateRequest) -> Event:
        """Apply the same normalized fields for create and full PUT update."""
        event.event_code = payload.event_code.strip()
        event.name = payload.name.strip()
        event.venue = payload.venue.strip()
        event.category = payload.category
        event.starts_at = payload.starts_at.astimezone(timezone.utc)
        event.ticket_price = payload.ticket_price
        event.seats_available = payload.seats_available
        return event
