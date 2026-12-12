"""FastAPI application factory."""

from fastapi import FastAPI

from app.api.health import router as health_router


def create_app() -> FastAPI:
    """Build the API application and register its HTTP routers."""
    application = FastAPI(title="Event Ticket Booking API")
    application.include_router(health_router)
    return application
