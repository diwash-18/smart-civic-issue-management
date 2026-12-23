"""Double-submit cookie CSRF protection for cookie-authenticated requests (DEC-17).

How React + Axios interacts with CSRF protection:
1. On POST /api/v1/auth/login, the backend sets:
   - `civic_access_token` (HttpOnly cookie; JavaScript CANNOT read it).
   - `civic_csrf_token` (readable cookie; same SameSite/Secure settings).
   It also returns `csrf_token` in the login JSON body.
2. React configures Axios with `withCredentials: true` so the browser sends cookies.
3. For every cookie-authenticated state-changing request (POST, PUT, PATCH, DELETE),
   React attaches header `X-CSRF-Token: <value from civic_csrf_token cookie>`.
4. FastAPI compares the header value to the cookie value in constant time.
"""

import hmac
import secrets

from fastapi import HTTPException, Request, Response, status

from app.core.config import get_settings

STATE_CHANGING_METHODS: frozenset[str] = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def generate_csrf_token() -> str:
    """Return a cryptographically strong CSRF token string."""
    return secrets.token_urlsafe(32)


def set_csrf_cookie(response: Response, token: str) -> None:
    """Set the readable CSRF token cookie alongside the HttpOnly auth cookie."""
    settings = get_settings()
    response.set_cookie(
        key=settings.csrf_cookie_name,
        value=token,
        httponly=False,
        secure=settings.effective_cookie_secure,
        samesite=settings.auth_cookie_samesite,
        domain=settings.auth_cookie_domain,
        path=settings.auth_cookie_path,
        max_age=settings.access_token_expire_minutes * 60,
    )


def clear_csrf_cookie(response: Response) -> None:
    """Expire and remove the CSRF token cookie."""
    settings = get_settings()
    response.delete_cookie(
        key=settings.csrf_cookie_name,
        domain=settings.auth_cookie_domain,
        path=settings.auth_cookie_path,
        secure=settings.effective_cookie_secure,
        samesite=settings.auth_cookie_samesite,
    )


def require_csrf(request: Request) -> None:
    """Validate double-submit CSRF token on cookie-authenticated state changes.

    Raises:
        HTTPException(403): If the request carries the auth cookie on a state-changing
            method and the CSRF cookie/header are missing or do not match.
    """
    if request.method not in STATE_CHANGING_METHODS:
        return

    settings = get_settings()
    auth_cookie = request.cookies.get(settings.auth_cookie_name)
    if not auth_cookie:
        return

    csrf_cookie = request.cookies.get(settings.csrf_cookie_name)
    csrf_header = request.headers.get(settings.csrf_header_name)

    if (
        not csrf_cookie
        or not csrf_header
        or not hmac.compare_digest(csrf_cookie, csrf_header)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )
