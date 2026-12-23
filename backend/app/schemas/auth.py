from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.config import get_settings


class RegisterRequest(BaseModel):
    """Public citizen registration payload.

    `extra='forbid'` blocks attempts to pass privileged fields such as `role`,
    `role_id`, `is_active`, or `is_synthetic`.
    """

    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr = Field(..., max_length=190)
    phone: Optional[str] = Field(default=None, max_length=25)
    password: str = Field(..., max_length=128)

    @field_validator("full_name")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters long.")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None

    @field_validator("password")
    @classmethod
    def validate_password_min_length(cls, value: str) -> str:
        min_length = get_settings().password_min_length
        if len(value) < min_length:
            raise ValueError(
                f"Password must be at least {min_length} characters long."
            )
        return value


class LoginRequest(BaseModel):
    """Credential login payload."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(..., max_length=190)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserProfileResponse(BaseModel):
    """Safe user profile returned by auth endpoints (no password hash or secrets)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: Optional[str]
    role: str
    is_active: bool
    created_at: datetime


class LoginResponse(BaseModel):
    """Login response body (JWT is set strictly in the HttpOnly cookie, never here)."""

    message: str
    user: UserProfileResponse
    csrf_token: str
    token_expires_in_seconds: int


class AuthMessageResponse(BaseModel):
    """Simple message response for logout and similar auth actions."""

    message: str
