"""Database access for user accounts."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


class UserRepository:
    """Small persistence boundary used by authentication services."""

    @staticmethod
    def get_by_email(session: Session, email: str) -> User | None:
        """Find an account by its normalized email address."""
        return session.scalar(select(User).where(User.email == email))

    @staticmethod
    def get_by_id(session: Session, user_id: int) -> User | None:
        """Find an account by the numeric ID stored in a token subject."""
        return session.get(User, user_id)

    @staticmethod
    def add(session: Session, user: User) -> User:
        """Persist an account and commit its transaction."""
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
