"""Authentication domain exceptions mapped centrally to HTTP responses."""


class DomainError(Exception):
    """Base type for expected application rule failures."""


class DuplicateEmailError(DomainError):
    """Registration attempted to reuse an existing email address."""


class InvalidCredentialsError(DomainError):
    """Login credentials are invalid or a bearer token cannot be trusted."""


class AuthenticationRequiredError(DomainError):
    """A protected route was called without an acceptable bearer token."""


class AdministratorRequiredError(DomainError):
    """A valid user lacks the administrator role required by the route."""


class DuplicateEventCodeError(DomainError):
    """An event create/update would reuse another event's code."""


class EventHasBookingsError(DomainError):
    """An event with retained booking history cannot be deleted."""


class EventNotFoundError(DomainError):
    """The requested event does not exist."""


class InsufficientSeatsError(DomainError):
    """Requested ticket count exceeds the event's remaining availability."""


class EventAlreadyStartedError(DomainError):
    """An event start instant has passed and ticket booking is no longer allowed."""


class BookingNotFoundError(DomainError):
    """A booking is missing or does not belong to the current user."""


class BookingAlreadyCancelledError(DomainError):
    """A cancelled booking cannot be cancelled or refunded again."""


class BookingEventStartedError(DomainError):
    """A booking can no longer be cancelled because its event has started."""
