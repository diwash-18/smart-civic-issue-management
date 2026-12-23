from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.security import (
    hash_password,
    password_needs_rehash,
    verify_dummy_password,
    verify_password,
)
from app.models.enums import RoleName
from app.models.role import Role
from app.models.user import User
from app.schemas.auth import RegisterRequest, UserProfileResponse

GENERIC_INVALID_CREDENTIALS_MSG = "Invalid email or password."


def serialize_user_profile(user: User) -> UserProfileResponse:
    """Map a User ORM instance to a safe public profile response schema."""
    return UserProfileResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        role=user.role.name,
        is_active=user.is_active,
        created_at=user.created_at,
    )


def register_citizen(db: Session, payload: RegisterRequest) -> User:
    """Register a new active CITIZEN account using Argon2id password hashing.

    Public registration always assigns the CITIZEN role and never accepts
    caller-supplied role or status fields.
    """
    existing = db.execute(
        select(User.id).where(User.email == payload.email)
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    citizen_role = db.execute(
        select(Role).where(Role.name == RoleName.CITIZEN.value)
    ).scalar_one_or_none()
    if citizen_role is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration is temporarily unavailable.",
        )

    user = User(
        role_id=citizen_role.id,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        is_active=True,
        is_synthetic=False,
    )
    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    created_user = db.execute(
        select(User)
        .options(selectinload(User.role))
        .where(User.id == user.id)
    ).scalar_one()
    return created_user


def authenticate_user(db: Session, email: str, password: str) -> User:
    """Authenticate an active user by email and password.

    Returns the exact same generic 401 error for unknown emails, wrong passwords,
    and inactive accounts to avoid leaking account existence or status.
    """
    user = db.execute(
        select(User)
        .options(selectinload(User.role))
        .where(User.email == email)
    ).scalar_one_or_none()

    if user is None:
        verify_dummy_password(password)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=GENERIC_INVALID_CREDENTIALS_MSG,
        )

    if not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=GENERIC_INVALID_CREDENTIALS_MSG,
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=GENERIC_INVALID_CREDENTIALS_MSG,
        )

    if password_needs_rehash(user.password_hash):
        user.password_hash = hash_password(password)
        db.commit()
        db.refresh(user)

    return user
