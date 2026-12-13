"""Seed a local database with demo accounts and event states for the UI."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import build_engine
from app.models import Booking, Event, EventCategory, User, UserRole
from app.security import hash_password

DEMO_ADMIN_EMAIL = "admin@example.com"
DEMO_ADMIN_PASSWORD = "DemoAdmin2026!"
DEMO_USER_EMAIL = "user@example.com"
DEMO_USER_PASSWORD = "DemoUser2026!"


def ensure_user(
    session: Session,
    *,
    email: str,
    password: str,
    role: UserRole,
) -> User:
    """Create or reset a known local demo account so the seed is repeatable."""
    user = session.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email, password_hash=hash_password(password), role=role)
        session.add(user)
    else:
        user.password_hash = hash_password(password)
        user.role = role
    session.flush()
    return user


def ensure_event(
    session: Session,
    *,
    event_code: str,
    name: str,
    venue: str,
    category: EventCategory,
    starts_at: datetime,
    ticket_price: Decimal,
    seats_available: int,
) -> None:
    """Create or refresh a sample event by its stable event code."""
    event = session.scalar(select(Event).where(Event.event_code == event_code))
    values = {
        "name": name,
        "venue": venue,
        "category": category,
        "starts_at": starts_at,
        "ticket_price": ticket_price,
        "seats_available": seats_available,
    }
    if event is None:
        session.add(Event(event_code=event_code, **values))
    else:
        for field, value in values.items():
            setattr(event, field, value)


def seed() -> None:
    """Populate the configured local database after its migration is applied."""
    settings = get_settings()
    engine = build_engine(settings.database_url)
    now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    try:
        with Session(engine) as session:
            ensure_user(
                session,
                email=DEMO_ADMIN_EMAIL,
                password=DEMO_ADMIN_PASSWORD,
                role=UserRole.ADMIN,
            )
            demo_user = ensure_user(
                session,
                email=DEMO_USER_EMAIL,
                password=DEMO_USER_PASSWORD,
                role=UserRole.USER,
            )
            # Re-running the demo seed should not accumulate duplicate history.
            session.execute(delete(Booking).where(Booking.user_id == demo_user.id))
            ensure_event(
                session,
                event_code="DEMO-JAZZ",
                name="Jazz by the Harbour",
                venue="Harbour Arts Hall",
                category=EventCategory.CONCERT,
                starts_at=now + timedelta(days=7),
                ticket_price=Decimal("1250.00"),
                seats_available=36,
            )
            ensure_event(
                session,
                event_code="DEMO-SUMMIT",
                name="Open Source Summit India",
                venue="Bengaluru Convention Centre",
                category=EventCategory.CONFERENCE,
                starts_at=now + timedelta(days=14),
                ticket_price=Decimal("0.00"),
                seats_available=0,
            )
            ensure_event(
                session,
                event_code="DEMO-THEATRE-PAST",
                name="The Last Monsoon",
                venue="Rangashankara",
                category=EventCategory.THEATRE,
                starts_at=now - timedelta(days=3),
                ticket_price=Decimal("650.00"),
                seats_available=42,
            )
            ensure_event(
                session,
                event_code="DEMO-FOOTBALL",
                name="City Lights Football Final",
                venue="National Arena",
                category=EventCategory.SPORTS,
                starts_at=now + timedelta(days=21),
                ticket_price=Decimal("900.00"),
                seats_available=120,
            )
            session.commit()
    finally:
        engine.dispose()

    print("Demo database seeded.")
    print(f"Admin: {DEMO_ADMIN_EMAIL} / {DEMO_ADMIN_PASSWORD}")
    print(f"User:  {DEMO_USER_EMAIL} / {DEMO_USER_PASSWORD}")
    print("Included: upcoming events, a sold-out event, and a past event.")


if __name__ == "__main__":
    seed()
