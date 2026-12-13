"""Validated request and response contracts for ticket bookings."""

from datetime import datetime
from decimal import Decimal

from pydantic import AliasPath, BaseModel, ConfigDict, Field

from app.models import BookingStatus


class BookingCreateRequest(BaseModel):
    """One or more tickets requested for a single event."""

    model_config = ConfigDict(extra="forbid")

    tickets: int = Field(ge=1, strict=True)


class BookingResponse(BaseModel):
    """Persisted booking details, including the agreed price snapshot."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    unit_price_snapshot: Decimal
    total_price: Decimal
    booked_at: datetime
    status: BookingStatus
    event_name: str = Field(validation_alias=AliasPath("event", "name"))
    event_venue: str = Field(validation_alias=AliasPath("event", "venue"))
    event_starts_at: datetime = Field(validation_alias=AliasPath("event", "starts_at"))
