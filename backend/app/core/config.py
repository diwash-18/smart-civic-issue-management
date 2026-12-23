from functools import lru_cache
from typing import Literal, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

ALLOWED_JWT_ALGORITHMS: frozenset[str] = frozenset({"HS256", "HS384", "HS512"})
MIN_JWT_SECRET_LENGTH: int = 32


class Settings(BaseSettings):
    """Application settings loaded strictly from environment variables / .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(
        default="Smart Civic Issue Management System",
        description="Human-readable application name.",
    )
    app_env: str = Field(
        default="development",
        description="Runtime environment (development, testing, production).",
    )
    app_debug: bool = Field(
        default=False,
        description="Enable debug mode for local development only.",
    )
    api_v1_prefix: str = Field(
        default="/api/v1",
        description="Base URL prefix for version 1 REST API routes.",
    )
    host: str = Field(
        default="127.0.0.1",
        description="ASGI server bind host.",
    )
    port: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="ASGI server bind port.",
    )

    # Optional full SQLAlchemy connection URL override (environment variable only).
    database_url: Optional[str] = Field(
        default=None,
        description="Optional full SQLAlchemy URL (overrides individual MYSQL_* variables).",
    )

    # Individual MySQL 8+ connection variables (no hardcoded credentials).
    mysql_user: Optional[str] = Field(default=None)
    mysql_password: Optional[str] = Field(default=None)
    mysql_host: Optional[str] = Field(default=None)
    mysql_port: int = Field(default=3306, ge=1, le=65535)
    mysql_database: Optional[str] = Field(default=None)

    # JWT authentication settings (DEC-17; no hardcoded secret).
    jwt_secret_key: Optional[str] = Field(
        default=None,
        description="Cryptographically strong signing secret (>= 32 chars).",
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="Explicit HMAC signing algorithm (HS256, HS384, or HS512).",
    )
    access_token_expire_minutes: int = Field(
        default=15,
        ge=1,
        le=60,
        description="Short-lived access-token lifetime in minutes (approved: 15).",
    )

    # HttpOnly cookie settings (DEC-17).
    auth_cookie_name: str = Field(default="civic_access_token")
    auth_cookie_secure: Optional[bool] = Field(
        default=None,
        description="If unset, defaults to True in production and False in local dev.",
    )
    auth_cookie_samesite: Literal["lax", "strict", "none"] = Field(default="lax")
    auth_cookie_domain: Optional[str] = Field(default=None)
    auth_cookie_path: str = Field(default="/")

    # CSRF protection settings (double-submit cookie pattern, DEC-17).
    csrf_cookie_name: str = Field(default="civic_csrf_token")
    csrf_header_name: str = Field(default="X-CSRF-Token")

    # Restricted CORS settings (comma-separated explicit origins; no wildcard with credentials).
    cors_allowed_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        description="Comma-separated list of explicit allowed frontend origins.",
    )

    # Password policy (DEC-18).
    password_min_length: int = Field(default=12, ge=12, le=128)

    # Configurable rate limits (DEC-19; in-memory single-instance dev limiter).
    rate_limit_enabled: bool = Field(default=True)
    rate_limit_login_max: int = Field(default=5, ge=1)
    rate_limit_login_window_seconds: int = Field(default=60, ge=1)
    rate_limit_register_max: int = Field(default=5, ge=1)
    rate_limit_register_window_seconds: int = Field(default=300, ge=1)
    rate_limit_logout_max: int = Field(default=20, ge=1)
    rate_limit_logout_window_seconds: int = Field(default=60, ge=1)

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        algo = value.strip().upper()
        if algo not in ALLOWED_JWT_ALGORITHMS:
            allowed = ", ".join(sorted(ALLOWED_JWT_ALGORITHMS))
            raise ValueError(f"Unsupported JWT algorithm '{value}'. Allowed: {allowed}.")
        return algo

    @field_validator("cors_allowed_origins")
    @classmethod
    def reject_wildcard_origin(cls, value: str) -> str:
        origins = [item.strip() for item in value.split(",") if item.strip()]
        if "*" in origins:
            raise ValueError(
                "Wildcard '*' is forbidden in CORS_ALLOWED_ORIGINS when credentials are enabled."
            )
        return ",".join(origins)

    @property
    def cors_origins_list(self) -> list[str]:
        """Return explicit validated CORS origin strings."""
        return [
            origin.strip()
            for origin in self.cors_allowed_origins.split(",")
            if origin.strip()
        ]

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() == "production"

    @property
    def effective_cookie_secure(self) -> bool:
        """Guarantee Secure cookies in production (and when SameSite=None)."""
        if self.is_production:
            if self.auth_cookie_secure is False:
                raise ValueError(
                    "AUTH_COOKIE_SECURE cannot be false when APP_ENV=production."
                )
            return True
        if self.auth_cookie_samesite == "none":
            return True
        return bool(self.auth_cookie_secure) if self.auth_cookie_secure is not None else False

    def get_jwt_secret_key(self) -> str:
        """Return the validated JWT signing secret from environment variables."""
        if not self.jwt_secret_key or len(self.jwt_secret_key) < MIN_JWT_SECRET_LENGTH:
            raise ValueError(
                f"JWT_SECRET_KEY must be set in environment variables and at least "
                f"{MIN_JWT_SECRET_LENGTH} characters long."
            )
        return self.jwt_secret_key

    def get_database_url(self) -> str:
        """Build and return the SQLAlchemy MySQL connection URL.

        Raises:
            ValueError: If neither DATABASE_URL nor all required MYSQL_* variables are set.
        """
        if self.database_url:
            return self.database_url

        missing: list[str] = []
        if not self.mysql_user:
            missing.append("MYSQL_USER")
        if self.mysql_password is None:
            missing.append("MYSQL_PASSWORD")
        if not self.mysql_host:
            missing.append("MYSQL_HOST")
        if not self.mysql_database:
            missing.append("MYSQL_DATABASE")

        if missing:
            missing_list = ", ".join(missing)
            raise ValueError(
                f"Database configuration is incomplete. Missing environment variables: {missing_list}. "
                "Copy backend/.env.example to backend/.env and provide your MySQL credentials."
            )

        url = URL.create(
            drivername="mysql+pymysql",
            username=self.mysql_user,
            password=self.mysql_password,
            host=self.mysql_host,
            port=self.mysql_port,
            database=self.mysql_database,
            query={"charset": "utf8mb4"},
        )
        return url.render_as_string(hide_password=False)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
