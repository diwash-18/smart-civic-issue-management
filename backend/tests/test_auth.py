from datetime import datetime, timedelta, timezone

from fastapi import Depends
from fastapi.testclient import TestClient
import jwt
import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import require_admin, require_citizen, require_officer
from app.core.config import Settings, get_settings
from app.core.rate_limit import rate_limiter
from app.core.security import create_access_token, hash_password, verify_password
from app.db.database import Base
from app.db.dependencies import get_db
from app.db.seed import seed_foundational_data
from app.main import create_app
import app.models  # noqa: F401
from app.models.enums import RoleName
from app.models.role import Role
from app.models.user import User

TEST_JWT_SECRET = "test-secret-key-that-is-clearly-longer-than-32-chars!"
VALID_PASSWORD = "StrongCivicPassword!2026"
ALLOWED_ORIGIN = "http://localhost:5173"
DISALLOWED_ORIGIN = "https://untrusted.example.com"


@pytest.fixture()
def auth_env(monkeypatch: pytest.MonkeyPatch):
    """Provide an isolated FastAPI app, SQLite DB, and configured auth env vars."""
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("JWT_SECRET_KEY", TEST_JWT_SECRET)
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
    monkeypatch.setenv("AUTH_COOKIE_SECURE", "false")
    monkeypatch.setenv("AUTH_COOKIE_SAMESITE", "lax")
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", f"{ALLOWED_ORIGIN},http://127.0.0.1:5173")
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "5")
    monkeypatch.setenv("RATE_LIMIT_LOGIN_WINDOW_SECONDS", "60")
    monkeypatch.setenv("RATE_LIMIT_REGISTER_MAX", "5")
    monkeypatch.setenv("RATE_LIMIT_REGISTER_WINDOW_SECONDS", "300")
    monkeypatch.setenv("RATE_LIMIT_LOGOUT_MAX", "20")
    monkeypatch.setenv("RATE_LIMIT_LOGOUT_WINDOW_SECONDS", "60")

    get_settings.cache_clear()
    rate_limiter.reset()

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )

    @event.listens_for(engine, "connect")
    def _enable_fk(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    session_factory = sessionmaker(
        bind=engine, autocommit=False, autoflush=False, expire_on_commit=False
    )

    with session_factory() as seed_db:
        seed_foundational_data(seed_db)

    app = create_app()

    # Mount test-only probe routes to verify reusable RBAC dependencies directly.
    @app.get("/_test/citizen-only")
    def _citizen_probe(user: User = Depends(require_citizen)) -> dict[str, str]:
        return {"role": user.role.name}

    @app.get("/_test/officer-only")
    def _officer_probe(user: User = Depends(require_officer)) -> dict[str, str]:
        return {"role": user.role.name}

    @app.get("/_test/admin-only")
    def _admin_probe(user: User = Depends(require_admin)) -> dict[str, str]:
        return {"role": user.role.name}

    def _override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db

    try:
        with TestClient(app) as client:
            yield {
                "client": client,
                "app": app,
                "session_factory": session_factory,
            }
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
        get_settings.cache_clear()
        rate_limiter.reset()


def _create_user_in_db(
    session_factory: sessionmaker[Session],
    email: str,
    role_name: RoleName,
    password: str = VALID_PASSWORD,
    is_active: bool = True,
) -> int:
    with session_factory() as db:
        role = db.execute(
            select(Role).where(Role.name == role_name.value)
        ).scalar_one()
        user = User(
            role_id=role.id,
            full_name=f"Test {role_name.value}",
            email=email,
            password_hash=hash_password(password),
            is_active=is_active,
            is_synthetic=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user.id


def test_register_citizen_success_and_argon2id_hash(auth_env) -> None:
    client: TestClient = auth_env["client"]
    session_factory = auth_env["session_factory"]

    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "  Asha Shrestha  ",
            "email": "Asha.Citizen@Example.com",
            "phone": "9800000000",
            "password": VALID_PASSWORD,
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["full_name"] == "Asha Shrestha"
    assert body["email"] == "asha.citizen@example.com"
    assert body["role"] == "CITIZEN"
    assert body["is_active"] is True
    assert "password_hash" not in body
    assert "password" not in body

    with session_factory() as db:
        user = db.execute(
            select(User).where(User.email == "asha.citizen@example.com")
        ).scalar_one()
        assert user.password_hash.startswith("$argon2id$")
        assert user.password_hash != VALID_PASSWORD
        assert verify_password(VALID_PASSWORD, user.password_hash) is True
        assert verify_password("WrongPassword!2026", user.password_hash) is False


def test_register_blocks_privilege_escalation_and_short_password(auth_env) -> None:
    client: TestClient = auth_env["client"]

    # Caller cannot supply role/role_id/is_active.
    for forbidden_field in (
        {"role": "ADMIN"},
        {"role": "OFFICER"},
        {"role_id": 3},
        {"is_active": False},
    ):
        payload = {
            "full_name": "Escalation Attempt",
            "email": "escalate@example.com",
            "password": VALID_PASSWORD,
            **forbidden_field,
        }
        res = client.post("/api/v1/auth/register", json=payload)
        assert res.status_code == 422

    # Minimum password length is 12 characters (DEC-18).
    short_res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Short Pass User",
            "email": "short@example.com",
            "password": "short11char",
        },
    )
    assert short_res.status_code == 422


def test_duplicate_registration_rejected(auth_env) -> None:
    client: TestClient = auth_env["client"]
    payload = {
        "full_name": "Duplicate Test",
        "email": "dup@example.com",
        "password": VALID_PASSWORD,
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201

    dup_res = client.post(
        "/api/v1/auth/register",
        json={**payload, "email": "DUP@EXAMPLE.COM"},
    )
    assert dup_res.status_code == 409


def test_login_sets_httponly_cookie_and_csrf_cookie(auth_env) -> None:
    client: TestClient = auth_env["client"]
    session_factory = auth_env["session_factory"]
    _create_user_in_db(session_factory, "login@example.com", RoleName.CITIZEN)

    res = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": VALID_PASSWORD},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["token_expires_in_seconds"] == 900
    assert body["user"]["email"] == "login@example.com"
    assert body["user"]["role"] == "CITIZEN"
    assert "password_hash" not in body["user"]
    assert "access_token" not in body
    assert body["csrf_token"]

    set_cookie_headers = res.headers.get_list("set-cookie")
    auth_header = next(h for h in set_cookie_headers if "civic_access_token=" in h)
    csrf_header = next(h for h in set_cookie_headers if "civic_csrf_token=" in h)

    assert "httponly" in auth_header.lower()
    assert "samesite=lax" in auth_header.lower()
    assert "max-age=900" in auth_header.lower()
    assert "path=/" in auth_header.lower()
    assert "httponly" not in csrf_header.lower()
    assert "samesite=lax" in csrf_header.lower()


def test_invalid_login_and_inactive_user_return_identical_generic_error(
    auth_env,
) -> None:
    client: TestClient = auth_env["client"]
    session_factory = auth_env["session_factory"]
    _create_user_in_db(session_factory, "active@example.com", RoleName.CITIZEN)
    _create_user_in_db(
        session_factory, "inactive@example.com", RoleName.CITIZEN, is_active=False
    )

    unknown_res = client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": VALID_PASSWORD},
    )
    wrong_pw_res = client.post(
        "/api/v1/auth/login",
        json={"email": "active@example.com", "password": "WrongPassword!999"},
    )
    inactive_res = client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@example.com", "password": VALID_PASSWORD},
    )

    assert unknown_res.status_code == 401
    assert wrong_pw_res.status_code == 401
    assert inactive_res.status_code == 401
    assert unknown_res.json()["detail"] == wrong_pw_res.json()["detail"]
    assert wrong_pw_res.json()["detail"] == inactive_res.json()["detail"]


def test_auth_me_requires_valid_active_token(auth_env) -> None:
    client: TestClient = auth_env["client"]
    session_factory = auth_env["session_factory"]
    user_id = _create_user_in_db(
        session_factory, "me@example.com", RoleName.CITIZEN
    )

    # Unauthenticated request rejected.
    assert client.get("/api/v1/auth/me").status_code == 401

    # Expired token rejected.
    now = datetime.now(timezone.utc)
    expired_token = jwt.encode(
        {
            "sub": str(user_id),
            "role": "CITIZEN",
            "type": "access",
            "jti": "expired-jti",
            "iat": int((now - timedelta(minutes=20)).timestamp()),
            "exp": int((now - timedelta(minutes=5)).timestamp()),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )
    client.cookies.set("civic_access_token", expired_token)
    assert client.get("/api/v1/auth/me").status_code == 401

    # Tampered token rejected.
    client.cookies.set("civic_access_token", expired_token + "tampered")
    assert client.get("/api/v1/auth/me").status_code == 401

    # Valid login works.
    client.cookies.clear()
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "me@example.com", "password": VALID_PASSWORD},
    )
    assert login_res.status_code == 200
    me_res = client.get("/api/v1/auth/me")
    assert me_res.status_code == 200
    me_body = me_res.json()
    assert me_body["email"] == "me@example.com"
    assert me_body["role"] == "CITIZEN"
    assert "password_hash" not in me_body

    # Deactivating account immediately blocks subsequent requests even with live JWT.
    with session_factory() as db:
        user = db.get(User, user_id)
        assert user is not None
        user.is_active = False
        db.commit()

    assert client.get("/api/v1/auth/me").status_code == 403


def test_csrf_validation_and_logout_cookie_clearing(auth_env) -> None:
    client: TestClient = auth_env["client"]
    session_factory = auth_env["session_factory"]
    _create_user_in_db(session_factory, "csrf@example.com", RoleName.CITIZEN)

    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "csrf@example.com", "password": VALID_PASSWORD},
    )
    csrf_token = login_res.json()["csrf_token"]

    # Missing CSRF header rejected.
    assert client.post("/api/v1/auth/logout").status_code == 403

    # Mismatched CSRF header rejected.
    assert (
        client.post(
            "/api/v1/auth/logout",
            headers={"X-CSRF-Token": "wrong-csrf-token"},
        ).status_code
        == 403
    )

    # Matching CSRF header clears both cookies.
    logout_res = client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": csrf_token},
    )
    assert logout_res.status_code == 200
    assert logout_res.json()["message"] == "Logged out successfully."

    set_cookies = logout_res.headers.get_list("set-cookie")
    assert any("civic_access_token=" in h and "max-age=0" in h.lower() for h in set_cookies)
    assert any("civic_csrf_token=" in h and "max-age=0" in h.lower() for h in set_cookies)
    assert client.get("/api/v1/auth/me").status_code == 401


def test_role_authorization_dependencies(auth_env) -> None:
    client: TestClient = auth_env["client"]
    session_factory = auth_env["session_factory"]

    accounts = {
        RoleName.CITIZEN: "citizen@example.com",
        RoleName.OFFICER: "officer@example.com",
        RoleName.ADMIN: "admin@example.com",
    }
    for role, email in accounts.items():
        _create_user_in_db(session_factory, email, role)

    for role, email in accounts.items():
        token = create_access_token(
            user_id=_get_user_id(session_factory, email),
            role_name=role.value,
        )
        client.cookies.set("civic_access_token", token)

        assert client.get("/_test/citizen-only").status_code == (
            200 if role == RoleName.CITIZEN else 403
        )
        assert client.get("/_test/officer-only").status_code == (
            200 if role == RoleName.OFFICER else 403
        )
        assert client.get("/_test/admin-only").status_code == (
            200 if role == RoleName.ADMIN else 403
        )

    # Changing DB role immediately overrides stale JWT role claim.
    citizen_id = _get_user_id(session_factory, "citizen@example.com")
    stale_admin_token = create_access_token(user_id=citizen_id, role_name="ADMIN")
    client.cookies.set("civic_access_token", stale_admin_token)
    assert client.get("/_test/admin-only").status_code == 403
    assert client.get("/_test/citizen-only").status_code == 200


def _get_user_id(session_factory: sessionmaker[Session], email: str) -> int:
    with session_factory() as db:
        return db.execute(select(User.id).where(User.email == email)).scalar_one()


def test_rate_limiting_on_login_and_register(auth_env) -> None:
    client: TestClient = auth_env["client"]

    # Login limit is 5 requests per 60s.
    for _ in range(5):
        res = client.post(
            "/api/v1/auth/login",
            json={"email": "nobody@example.com", "password": "BadPassword!123"},
        )
        assert res.status_code == 401

    limited_login = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "BadPassword!123"},
    )
    assert limited_login.status_code == 429
    assert "Retry-After" in limited_login.headers

    # Register limit is 5 requests per 300s.
    for i in range(5):
        res = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": f"Rate User {i}",
                "email": f"rate{i}@example.com",
                "password": VALID_PASSWORD,
            },
        )
        assert res.status_code == 201

    limited_reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Rate User Overflow",
            "email": "rate_overflow@example.com",
            "password": VALID_PASSWORD,
        },
    )
    assert limited_reg.status_code == 429
    assert "Retry-After" in limited_reg.headers


def test_cors_allows_explicit_origin_and_blocks_untrusted_or_wildcard(
    auth_env,
) -> None:
    client: TestClient = auth_env["client"]

    allowed_preflight = client.options(
        "/api/v1/auth/login",
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type, X-CSRF-Token",
        },
    )
    assert allowed_preflight.status_code == 200
    assert allowed_preflight.headers.get("access-control-allow-origin") == ALLOWED_ORIGIN
    assert allowed_preflight.headers.get("access-control-allow-credentials") == "true"

    blocked_preflight = client.options(
        "/api/v1/auth/login",
        headers={
            "Origin": DISALLOWED_ORIGIN,
            "Access-Control-Request-Method": "POST",
        },
    )
    assert blocked_preflight.headers.get("access-control-allow-origin") is None

    with pytest.raises(ValueError, match="Wildcard"):
        Settings(_env_file=None, cors_allowed_origins="*")

    prod_bad_cookie = Settings(
        _env_file=None, app_env="production", auth_cookie_secure=False
    )
    with pytest.raises(ValueError, match="AUTH_COOKIE_SECURE"):
        _ = prod_bad_cookie.effective_cookie_secure

    prod_default_cookie = Settings(
        _env_file=None, app_env="production", auth_cookie_secure=None
    )
    assert prod_default_cookie.effective_cookie_secure is True
