"""Password hashing and signed bearer-token helpers."""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

ALGORITHM = "HS256"
BCRYPT_ROUNDS = 12


def hash_password(password: str) -> str:
    """Hash a password with bcrypt; the original password is never stored."""
    password_bytes = password.encode("utf-8")
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt(rounds=BCRYPT_ROUNDS)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Compare a submitted password to its bcrypt hash without revealing it."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(
    user_id: int,
    secret_key: str,
    expires_after: timedelta = timedelta(minutes=30),
) -> str:
    """Sign a short-lived JWT whose subject identifies the user row."""
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + expires_after,
    }
    return jwt.encode(claims, secret_key, algorithm=ALGORITHM)
