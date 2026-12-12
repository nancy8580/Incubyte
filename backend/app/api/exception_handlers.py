"""Central HTTP mapping for expected domain errors."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import (
    AdministratorRequiredError,
    AuthenticationRequiredError,
    BookingAlreadyCancelledError,
    BookingEventStartedError,
    BookingNotFoundError,
    DuplicateEmailError,
    DuplicateEventCodeError,
    EventAlreadyStartedError,
    EventHasBookingsError,
    EventNotFoundError,
    InsufficientSeatsError,
    InvalidCredentialsError,
)


def register_exception_handlers(application: FastAPI) -> None:
    """Map domain failures to stable API status codes in one place."""
    @application.exception_handler(DuplicateEmailError)
    async def duplicate_email_handler(request: Request, error: DuplicateEmailError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(error)})

    @application.exception_handler(AuthenticationRequiredError)
    @application.exception_handler(InvalidCredentialsError)
    async def authentication_error_handler(request: Request, error: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content={"detail": str(error)},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @application.exception_handler(AdministratorRequiredError)
    async def administrator_required_handler(
        request: Request, error: AdministratorRequiredError
    ) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(error)})

    @application.exception_handler(DuplicateEventCodeError)
    @application.exception_handler(EventHasBookingsError)
    async def event_conflict_handler(request: Request, error: Exception) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(error)})

    @application.exception_handler(EventNotFoundError)
    async def event_not_found_handler(request: Request, error: EventNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @application.exception_handler(InsufficientSeatsError)
    async def insufficient_seats_handler(
        request: Request, error: InsufficientSeatsError
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(error)})

    @application.exception_handler(EventAlreadyStartedError)
    async def event_started_handler(
        request: Request, error: EventAlreadyStartedError
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(error)})

    @application.exception_handler(BookingNotFoundError)
    async def booking_not_found_handler(
        request: Request, error: BookingNotFoundError
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @application.exception_handler(BookingAlreadyCancelledError)
    @application.exception_handler(BookingEventStartedError)
    async def booking_cancellation_conflict_handler(
        request: Request, error: Exception
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(error)})
