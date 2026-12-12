"""Validated event request and response schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.models import EventCategory

EventCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
EventName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
VenueName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
SearchText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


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


class AddSeatsRequest(BaseModel):
    """Validated positive integer quantity for event capacity increases."""

    model_config = ConfigDict(extra="forbid")

    seats: int = Field(gt=0, strict=True)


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


class EventSearchParams(BaseModel):
    """Optional, AND-combined search filters from query parameters."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    name: SearchText | None = None
    venue: SearchText | None = None
    category: EventCategory | None = None
    from_datetime: AwareDatetime | None = Field(default=None, alias="from")
    to_datetime: AwareDatetime | None = Field(default=None, alias="to")
    min_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    max_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)

    @model_validator(mode="after")
    def ranges_are_ordered(self) -> "EventSearchParams":
        """Reject inverted ranges before they reach the query builder."""
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price must be less than or equal to max_price")
        if (
            self.from_datetime is not None
            and self.to_datetime is not None
            and self.from_datetime > self.to_datetime
        ):
            raise ValueError("from must be earlier than or equal to to")
        return self
