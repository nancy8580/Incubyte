"""FastAPI application factory."""

from fastapi import FastAPI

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
    application.include_router(health_router)
    return application
