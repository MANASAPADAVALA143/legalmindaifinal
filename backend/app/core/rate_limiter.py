from __future__ import annotations

import time
from collections import defaultdict
from typing import Callable, Dict, Iterable, List, Optional

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp


class RateLimiterMiddleware(BaseHTTPMiddleware):
    """
    Very simple in-memory IP-based rate limiter.

    For production, you will generally want to back this with Redis and
    potentially perform rate limiting at the API gateway / load balancer.
    """

    def __init__(
        self,
        app: ASGIApp,
        requests: int,
        window_seconds: int,
        trusted_proxies: Optional[List[str]] = None,
    ) -> None:
        super().__init__(app)
        self.requests = requests
        self.window = window_seconds
        self.trusted_proxies = trusted_proxies or []
        self._hits: Dict[str, List[float]] = defaultdict(list)

    def _get_client_ip(self, request: Request) -> str:
        x_forwarded_for: Optional[str] = request.headers.get("x-forwarded-for")
        if x_forwarded_for and any(proxy in (request.client.host or "") for proxy in self.trusted_proxies):
            # Take the first IP in the X-Forwarded-For chain
            return x_forwarded_for.split(",")[0].strip()
        return request.client.host or "unknown"

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        client_ip = self._get_client_ip(request)
        now = time.time()

        window_start = now - self.window
        hits: List[float] = self._hits[client_ip]

        # Drop hits outside the window
        self._hits[client_ip] = [ts for ts in hits if ts > window_start]

        if len(self._hits[client_ip]) >= self.requests:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please try again later."},
            )

        self._hits[client_ip].append(now)
        return await call_next(request)

