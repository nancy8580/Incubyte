"""FastAPI application factory."""

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.bookings import event_booking_router, router as bookings_router
from app.api.exception_handlers import register_exception_handlers
from app.api.events import router as events_router
from app.api.health import router as health_router
from app.core.config import Settings, get_settings
from app.core.database import build_engine, build_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the API application and attach its database infrastructure."""
    runtime_settings = settings or get_settings()
    application = FastAPI(title="Event Ticket Booking API")
    engine = build_engine(runtime_settings.database_url)
    application.state.engine = engine
    application.state.session_factory = build_session_factory(engine)
    application.state.settings = runtime_settings
    application.include_router(health_router)
    application.include_router(auth_router)
    application.include_router(bookings_router)
    application.include_router(event_booking_router)
    application.include_router(events_router)
    register_exception_handlers(application)
    return application
