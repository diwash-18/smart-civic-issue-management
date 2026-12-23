from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.csrf import (
    clear_csrf_cookie,
    generate_csrf_token,
    require_csrf,
    set_csrf_cookie,
)
from app.core.rate_limit import create_rate_limit_dependency
from app.core.security import clear_auth_cookie, create_access_token, set_auth_cookie
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.auth import (
    AuthMessageResponse,
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    UserProfileResponse,
)
from app.services.auth_service import (
    authenticate_user,
    register_citizen,
    serialize_user_profile,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

_register_rate_limit = create_rate_limit_dependency(
    scope="auth_register",
    max_requests_attr="rate_limit_register_max",
    window_seconds_attr="rate_limit_register_window_seconds",
)
_login_rate_limit = create_rate_limit_dependency(
    scope="auth_login",
    max_requests_attr="rate_limit_login_max",
    window_seconds_attr="rate_limit_login_window_seconds",
)
_logout_rate_limit = create_rate_limit_dependency(
    scope="auth_logout",
    max_requests_attr="rate_limit_logout_max",
    window_seconds_attr="rate_limit_logout_window_seconds",
)


@router.post(
    "/register",
    response_model=UserProfileResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(_register_rate_limit)],
    summary="Register a new citizen account",
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    """Create a public CITIZEN account with Argon2id password hashing."""
    user = register_citizen(db, payload)
    return serialize_user_profile(user)


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(_login_rate_limit)],
    summary="Authenticate and issue HttpOnly JWT cookie",
)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate an active user and issue JWT + CSRF cookies."""
    settings = get_settings()
    user = authenticate_user(db, payload.email, payload.password)

    access_token = create_access_token(user_id=user.id, role_name=user.role.name)
    csrf_token = generate_csrf_token()

    set_auth_cookie(response, access_token)
    set_csrf_cookie(response, csrf_token)

    return LoginResponse(
        message="Login successful.",
        user=serialize_user_profile(user),
        csrf_token=csrf_token,
        token_expires_in_seconds=settings.access_token_expire_minutes * 60,
    )


@router.post(
    "/logout",
    response_model=AuthMessageResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(_logout_rate_limit), Depends(require_csrf)],
    summary="Clear authentication and CSRF cookies",
)
def logout(response: Response) -> AuthMessageResponse:
    """Clear auth and CSRF cookies from the client browser.

    Note: Because MVP uses stateless short-lived JWTs without a server-side
    revocation list, clearing the cookie does NOT revoke a previously captured
    token prior to its expiration (default: 15 minutes).
    """
    clear_auth_cookie(response)
    clear_csrf_cookie(response)
    return AuthMessageResponse(message="Logged out successfully.")


@router.get(
    "/me",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get authenticated user's profile and role",
)
def read_current_user(
    current_user: User = Depends(get_current_user),
) -> UserProfileResponse:
    """Return safe profile details for the authenticated active user."""
    return serialize_user_profile(current_user)
