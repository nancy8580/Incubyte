"""Portable string enums used by database models."""

from enum import Enum


class UserRole(str, Enum):
    """Authorization role assigned to a user account."""

    USER = "user"
    ADMIN = "admin"


class EventCategory(str, Enum):
    """Categories allowed by the assessment."""

    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"


class BookingStatus(str, Enum):
    """Lifecycle status of a ticket booking."""

    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
