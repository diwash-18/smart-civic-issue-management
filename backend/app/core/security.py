from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Response
import jwt
from jwt import InvalidTokenError

from app.core.config import get_settings

# Argon2id password hasher (DEC-18).
_password_hasher = PasswordHasher(type=Type.ID)

# Pre-computed dummy Argon2id hash used during login when an email is not found,
# keeping response timing comparable to reduce user-enumeration timing leaks.
_DUMMY_PASSWORD_HASH: str = _password_hasher.hash("dummy-timing-equalizer-value")

REQUIRED_JWT_CLAIMS: list[str] = ["sub", "role", "iat", "exp", "jti", "type"]


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against an Argon2id hash."""
    try:
        return _password_hasher.verify(password_hash, plain_password)
    except (VerifyMismatchError, InvalidHashError, VerificationError):
        return False


def verify_dummy_password(plain_password: str) -> None:
    """Execute a dummy Argon2id verification to equalize timing for unknown emails."""
    verify_password(plain_password, _DUMMY_PASSWORD_HASH)


def password_needs_rehash(password_hash: str) -> bool:
    """Return True if an existing Argon2id hash should be upgraded on next login."""
    try:
        return _password_hasher.check_needs_rehash(password_hash)
    except InvalidHashError:
        return True


def create_access_token(user_id: int, role_name: str) -> str:
    """Issue a short-lived signed JWT access token (no refresh tokens in MVP)."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role_name,
        "type": "access",
        "jti": str(uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    return jwt.encode(
        payload,
        settings.get_jwt_secret_key(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict[str, Any]:
    """Validate signature, explicit algorithm, expiration, and required claims.

    Raises:
        jwt.InvalidTokenError: If validation fails for any reason.
    """
    settings = get_settings()
    payload: dict[str, Any] = jwt.decode(
        token,
        settings.get_jwt_secret_key(),
        algorithms=[settings.jwt_algorithm],
        options={"require": REQUIRED_JWT_CLAIMS},
    )
    if payload.get("type") != "access":
        raise InvalidTokenError("Invalid token type.")
    return payload


def set_auth_cookie(response: Response, token: str) -> None:
    """Set the signed JWT access token in an HttpOnly cookie (DEC-17)."""
    settings = get_settings()
    response.set_cookie(
        key=settings.auth_cookie_name,
        value=token,
        httponly=True,
        secure=settings.effective_cookie_secure,
        samesite=settings.auth_cookie_samesite,
        domain=settings.auth_cookie_domain,
        path=settings.auth_cookie_path,
        max_age=settings.access_token_expire_minutes * 60,
    )


def clear_auth_cookie(response: Response) -> None:
    """Expire and remove the HttpOnly authentication cookie.

    Note: Clearing a cookie removes it from the browser but does NOT cryptographically
    revoke an already-issued stateless JWT before its short expiry (15 minutes).
    """
    settings = get_settings()
    response.delete_cookie(
        key=settings.auth_cookie_name,
        domain=settings.auth_cookie_domain,
        path=settings.auth_cookie_path,
        httponly=True,
        secure=settings.effective_cookie_secure,
        samesite=settings.auth_cookie_samesite,
    )
