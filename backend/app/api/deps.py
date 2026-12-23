from collections.abc import Callable

from fastapi import Depends, HTTPException, Request, status
from jwt import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.security import decode_access_token
from app.db.dependencies import get_db
from app.models.enums import RoleName
from app.models.user import User


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """Authenticate request from the HttpOnly JWT cookie and load active User.

    Always verifies the user record and role from the database rather than relying
    solely on the role claim inside the JWT, so account deactivation or role changes
    take effect immediately on subsequent requests.
    """
    settings = get_settings()
    token = request.cookies.get(settings.auth_cookie_name)
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required.",
    )

    if not token:
        raise unauthorized

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError("Invalid subject ID.")
    except (InvalidTokenError, KeyError, TypeError, ValueError):
        raise unauthorized

    user = db.execute(
        select(User)
        .options(selectinload(User.role))
        .where(User.id == user_id)
    ).scalar_one_or_none()

    if user is None:
        raise unauthorized

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive.",
        )

    return user


def require_roles(*allowed_roles: RoleName) -> Callable[[User], User]:
    """Return a reusable FastAPI dependency enforcing one or more allowed roles."""
    allowed_values = frozenset(role.value for role in allowed_roles)

    def _check_role(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role is None or current_user.role.name not in allowed_values:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions.",
            )
        return current_user

    return _check_role


require_citizen = require_roles(RoleName.CITIZEN)
require_officer = require_roles(RoleName.OFFICER)
require_admin = require_roles(RoleName.ADMIN)
