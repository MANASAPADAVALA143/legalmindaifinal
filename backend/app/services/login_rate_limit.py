from __future__ import annotations

"""
Simple in-memory rate limiting helpers for authentication endpoints.

For production deployments behind multiple instances, you should replace this
with a shared store such as Redis. This implementation is sufficient for a
single-process deployment and development.
"""

import time
from typing import DefaultDict, Dict, List

from collections import defaultdict

# Default window and limits: 5 attempts per 15 minutes per key (e.g. ip:email)
LOGIN_WINDOW_SECONDS = 15 * 60
LOGIN_MAX_ATTEMPTS = 5

_attempts: DefaultDict[str, List[float]] = defaultdict(list)


def check_login_allowed(key: str) -> bool:
    """
    Return True if the caller is allowed to attempt login for the given key.

    The key is typically a combination of IP address and email, e.g. "ip:email".
    """
    now = time.time()
    window_start = now - LOGIN_WINDOW_SECONDS
    attempts = [ts for ts in _attempts[key] if ts >= window_start]
    _attempts[key] = attempts
    return len(attempts) < LOGIN_MAX_ATTEMPTS


def register_login_attempt(key: str) -> None:
    """
    Record a failed login attempt for the given key.
    """
    _attempts[key].append(time.time())

