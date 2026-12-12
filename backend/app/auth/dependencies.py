"""FastAPI dependencies that authenticate users and enforce admin access."""

from typing import Annotated, cast

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.domain.exceptions import (
    AdministratorRequiredError,
    AuthenticationRequiredError,
    InvalidCredentialsError,
)
from app.models import User, UserRole
from app.repositories.user_repository import UserRepository
from app.security import ALGORITHM

bearer_auth = HTTPBearer(auto_error=False)


def get_current_user(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_auth)
    ],
    session: Annotated[Session, Depends(get_db_session)],
) -> User:
    """Decode bearer token and load the account it identifies from the DB."""
    if credentials is None:
        raise AuthenticationRequiredError("Authentication is required")

    try:
        claims = jwt.decode(
            credentials.credentials,
            request.app.state.settings.secret_key,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        user_id = int(cast(str, claims["sub"]))
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError) as error:
        raise InvalidCredentialsError("Invalid or expired bearer token") from error

    user = UserRepository.get_by_id(session, user_id)
    if user is None:
        raise InvalidCredentialsError("Invalid or expired bearer token")
    return user


def require_admin(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Allow only accounts whose current database role is administrator."""
    if current_user.role is not UserRole.ADMIN:
        raise AdministratorRequiredError("Administrator access is required")
    return current_user
