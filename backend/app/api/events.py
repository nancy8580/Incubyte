"""Authenticated event listing and administrator event management routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_admin
from app.core.database import get_db_session
from app.models import User
from app.schemas.bookings import BookingCreateRequest, BookingResponse
from app.schemas.events import (
    AddSeatsRequest,
    EventCreateRequest,
    EventResponse,
    EventSearchParams,
    EventUpdateRequest,
)
from app.services.event_service import EventService
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api/events", tags=["events"])
event_service = EventService()
booking_service = BookingService()


@router.get("", response_model=list[EventResponse])
def list_events(
    _current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db_session)],
) -> list[EventResponse]:
    """List upcoming events in start-time order for any signed-in user."""
    return event_service.list_upcoming(session)


@router.get("/search", response_model=list[EventResponse])
def search_events(
    filters: Annotated[EventSearchParams, Query()],
    _current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db_session)],
) -> list[EventResponse]:
    """Search upcoming events with any combination of supported filters."""
    return event_service.search_upcoming(session, filters)


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    _admin: Annotated[User, Depends(require_admin)],
    session: Annotated[Session, Depends(get_db_session)],
) -> EventResponse:
    """Create an event for an administrator."""
    return event_service.create(session, payload)


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdateRequest,
    _admin: Annotated[User, Depends(require_admin)],
    session: Annotated[Session, Depends(get_db_session)],
) -> EventResponse:
    """Replace an event's mutable fields for an administrator."""
    return event_service.update(session, event_id, payload)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    _admin: Annotated[User, Depends(require_admin)],
    session: Annotated[Session, Depends(get_db_session)],
) -> Response:
    """Delete an event only when its booking history is empty."""
    event_service.delete(session, event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_event_seats(
    event_id: int,
    payload: AddSeatsRequest,
    _admin: Annotated[User, Depends(require_admin)],
    session: Annotated[Session, Depends(get_db_session)],
) -> EventResponse:
    """Increase available event seats for an administrator."""
    return event_service.add_seats(session, event_id, payload.seats)


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    payload: BookingCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db_session)],
) -> BookingResponse:
    """Book a positive number of tickets for the authenticated user."""
    return booking_service.book(session, event_id, current_user.id, payload.tickets)
