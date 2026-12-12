"""Routes for the authenticated user's booking history and cancellations."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db_session
from app.models import User
from app.schemas.bookings import BookingResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api/bookings", tags=["bookings"])
booking_service = BookingService()


@router.get("/me", response_model=list[BookingResponse])
def list_my_bookings(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db_session)],
) -> list[BookingResponse]:
    """Return only the current user's booking history, newest first."""
    return booking_service.list_for_user(session, current_user.id)


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db_session)],
) -> BookingResponse:
    """Cancel one of the current user's eligible bookings."""
    return booking_service.cancel(session, booking_id, current_user.id)
