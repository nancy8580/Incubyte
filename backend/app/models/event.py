"""Event details and current ticket availability."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, Enum as SqlEnum, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UTCDateTime
from app.models.enums import EventCategory


class Event(Base):
    """An event for which users may book tickets."""

    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("seats_available >= 0", name="seats_nonnegative"),
        CheckConstraint("ticket_price >= 0", name="price_nonnegative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    venue: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[EventCategory] = mapped_column(
        SqlEnum(
            EventCategory,
            name="event_category",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda categories: [category.value for category in categories],
        ),
        nullable=False,
    )
    starts_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2, asdecimal=True), nullable=False)
    seats_available: Mapped[int] = mapped_column(nullable=False)

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="event",
        passive_deletes="all",
    )
