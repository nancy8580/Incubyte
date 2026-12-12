"""Validated request and response shapes for authentication routes."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """Public registration fields; role is intentionally not accepted."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, password: str) -> str:
        """Enforce bcrypt's byte limit as multibyte text may exceed 72 bytes."""
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must be no more than 72 UTF-8 bytes")
        return password


class LoginRequest(BaseModel):
    """Credentials submitted to exchange for a bearer token."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, password: str) -> str:
        """Prevent bcrypt from rejecting overlong UTF-8 input at runtime."""
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must be no more than 72 UTF-8 bytes")
        return password


class UserResponse(BaseModel):
    """Safe account fields returned by registration."""

    id: int
    email: str
    role: str


class TokenResponse(BaseModel):
    """OAuth2-compatible signed bearer-token response."""

    access_token: str
    token_type: str = "bearer"
