"""Configurable sliding-window in-memory rate limiter (DEC-19).

LIMITATION NOTICE:
This limiter stores request timestamps in process memory and is suitable ONLY for
single-instance local development or a single-worker pilot deployment. For multi-worker
or multi-instance production deployments, replace the storage backend with a shared
store (e.g., Redis) after explicit architectural approval.
"""

from collections import deque
from math import ceil
from threading import Lock
import time
from typing import Callable

from fastapi import HTTPException, Request, status

from app.core.config import get_settings


class InMemoryRateLimiter:
    """Thread-safe sliding-window rate limiter keyed by (scope, client identifier)."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._events: dict[tuple[str, str], deque[float]] = {}

    def check(self, scope: str, key: str, max_requests: int, window_seconds: int) -> None:
        """Record an event or raise HTTP 429 if the limit is exceeded."""
        now = time.monotonic()
        cutoff = now - window_seconds
        bucket_key = (scope, key)

        with self._lock:
            bucket = self._events.setdefault(bucket_key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= max_requests:
                retry_after = max(1, ceil(window_seconds - (now - bucket[0])))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please try again later.",
                    headers={"Retry-After": str(retry_after)},
                )

            bucket.append(now)

    def reset(self) -> None:
        """Clear all recorded rate-limit buckets (intended for isolated tests)."""
        with self._lock:
            self._events.clear()


rate_limiter = InMemoryRateLimiter()


def _get_client_key(request: Request) -> str:
    """Return a best-effort client identifier for rate limiting."""
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def create_rate_limit_dependency(
    scope: str,
    max_requests_attr: str,
    window_seconds_attr: str,
) -> Callable[[Request], None]:
    """Create a FastAPI dependency enforcing configured limits for a named scope."""

    def _enforce(request: Request) -> None:
        settings = get_settings()
        if not settings.rate_limit_enabled:
            return
        max_requests = int(getattr(settings, max_requests_attr))
        window_seconds = int(getattr(settings, window_seconds_attr))
        rate_limiter.check(
            scope=scope,
            key=_get_client_key(request),
            max_requests=max_requests,
            window_seconds=window_seconds,
        )

    return _enforce
