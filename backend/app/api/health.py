"""Health check route for the API process."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return a small response when the API process can serve requests."""
    return {"status": "ok"}
