"""Registration and login use cases."""

from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.domain.exceptions import DuplicateEmailError, InvalidCredentialsError
from app.models import User, UserRole
from app.repositories.user_repository import UserRepository
from app.security import create_access_token, hash_password, verify_password


class AuthService:
    """Apply account rules and coordinate user persistence and security."""

    def __init__(self, user_repository: type[UserRepository] = UserRepository) -> None:
        """Accept a repository class so persistence can be substituted in tests."""
        self.user_repository = user_repository

    def register(self, session: Session, email: str, password: str, settings: Settings) -> User:
        """Create a user, granting admin only to an allowlisted email."""
        normalized_email = email.strip().lower()
        if self.user_repository.get_by_email(session, normalized_email) is not None:
            raise DuplicateEmailError("An account with this email already exists")

        role = UserRole.ADMIN if settings.is_admin_email(normalized_email) else UserRole.USER
        user = User(
            email=normalized_email,
            password_hash=hash_password(password),
            role=role,
        )
        try:
            self.user_repository.add(session, user)
        except IntegrityError as error:
            session.rollback()
            raise DuplicateEmailError("An account with this email already exists") from error
        return user

    def login(
        self,
        session: Session,
        email: str,
        password: str,
        settings: Settings,
    ) -> str:
        """Check credentials and return a short-lived JWT on success."""
        normalized_email = email.strip().lower()
        user = self.user_repository.get_by_email(session, normalized_email)
        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Invalid email or password")
        return create_access_token(
            user.id,
            settings.secret_key,
            expires_after=timedelta(minutes=settings.access_token_expire_minutes),
        )
