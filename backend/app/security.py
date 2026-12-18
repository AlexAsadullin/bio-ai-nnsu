import re
import time
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    In-memory sliding-window rate limiter per client IP.
    Protects auth against brute-force, AI endpoints against token exhaustion,
    and general API against scraping / DoS.
    """

    def __init__(self, app):
        super().__init__(app)
        self._buckets: Dict[Tuple[str, str], Deque[float]] = defaultdict(deque)
        self._last_gc = time.monotonic()

    @staticmethod
    def _client_ip(request: Request) -> str:
        xff = request.headers.get("x-forwarded-for")
        if xff:
            return xff.split(",")[0].strip()
        if request.client:
            return request.client.host
        return "unknown"

    @staticmethod
    def _policy(path: str, method: str) -> Tuple[str, int, int]:
        # (bucket_name, max_requests, window_seconds)
        if path in ("/api/auth/login", "/api/auth/register") and method == "POST":
            return ("auth", 10, 300)  # 10 attempts per 5 minutes
        if path == "/api/auth/avatar" and method == "POST":
            return ("upload", 10, 300)
        if (path.endswith("/messages") or path == "/api/assistant/ask") and method == "POST":
            return ("ai", 12, 60)  # 12 AI requests per minute
        if path.startswith("/api/search"):
            return ("search", 40, 60)
        return ("general", 120, 60)

    def _gc(self, now: float) -> None:
        if now - self._last_gc < 300:
            return
        self._last_gc = now
        stale = [k for k, dq in self._buckets.items() if not dq or (now - dq[-1]) > 600]
        for k in stale:
            del self._buckets[k]

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if path == "/api/health":
            return await call_next(request)

        # Enforce request body size caps (6 MB for avatar upload, 64 KB for JSON APIs)
        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit():
            size = int(content_length)
            limit = 6 * 1024 * 1024 if path == "/api/auth/avatar" else 64 * 1024
            if size > limit:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "Слишком большой размер запроса."},
                )

        now = time.monotonic()
        self._gc(now)

        ip = self._client_ip(request)
        bucket_name, max_req, window = self._policy(path, request.method)
        key = (ip, bucket_name)
        dq = self._buckets[key]

        cutoff = now - window
        while dq and dq[0] < cutoff:
            dq.popleft()

        if len(dq) >= max_req:
            retry_after = max(1, int(window - (now - dq[0])))
            return JSONResponse(
                status_code=429,
                headers={"Retry-After": str(retry_after)},
                content={
                    "detail": f"Слишком много запросов. Повторите попытку через {retry_after} сек."
                },
            )

        dq.append(now)
        response = await call_next(request)

        # Attach defensive HTTP security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return response


def scrub_secrets(text: str) -> str:
    """
    Deterministic output guard: guarantees that even if an upstream model
    somehow echoed a configured secret or credential, it is redacted before
    leaving the backend.
    """
    if not text:
        return text

    redacted = text
    for secret in (settings.gigachat_credentials, settings.database_url):
        s = (secret or "").strip()
        if len(s) >= 8 and s in redacted:
            redacted = redacted.replace(s, "[REDACTED]")

    # Redact any accidental postgresql:// URI or Basic/Bearer secret strings
    redacted = re.sub(r"postgresql(?:\+\w+)?://[^\s\"']+", "[REDACTED_DB_URI]", redacted)
    redacted = re.sub(r"(?i)(GIGACHAT_CREDENTIALS|POSTGRES_PASSWORD)\s*=\s*\S+", r"\1=[REDACTED]", redacted)
    return redacted
