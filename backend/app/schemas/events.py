"""Validated event request and response schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

from app.models import EventCategory

EventCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
EventName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
VenueName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class EventFields(BaseModel):
    """Fields required to create or fully replace an event."""

    model_config = ConfigDict(extra="forbid")

    event_code: EventCode
    name: EventName
    venue: VenueName
    category: EventCategory
    starts_at: AwareDatetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    seats_available: int = Field(ge=0, strict=True)


class EventCreateRequest(EventFields):
    """Validated body for creating an event."""


class EventUpdateRequest(EventFields):
    """Validated body for replacing an event with PUT."""


class EventResponse(BaseModel):
    """Public representation of an event."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime
    ticket_price: Decimal
    seats_available: int
