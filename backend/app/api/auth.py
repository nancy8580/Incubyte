"""Registration and login HTTP routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db_session
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])
auth_service = AuthService()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    request: Request,
    session: Annotated[Session, Depends(get_db_session)],
) -> UserResponse:
    """Register a normal or allowlisted administrator account."""
    user = auth_service.register(
        session,
        str(payload.email),
        payload.password,
        request.app.state.settings,
    )
    return UserResponse(id=user.id, email=user.email, role=user.role.value)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    session: Annotated[Session, Depends(get_db_session)],
) -> TokenResponse:
    """Validate credentials and return a bearer token."""
    access_token = auth_service.login(
        session,
        str(payload.email),
        payload.password,
        request.app.state.settings,
    )
    return TokenResponse(access_token=access_token)


@router.get("/me", response_model=UserResponse)
def current_user(
    user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    """Return the current database identity and role for the active token."""
    return UserResponse(id=user.id, email=user.email, role=user.role.value)
