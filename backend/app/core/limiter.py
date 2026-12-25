"""Rate limiter configured via slowapi with graceful fallback."""

from __future__ import annotations

try:
    from slowapi import Limiter
    from slowapi.util import get_remote_address

    limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])
    SLOWAPI_AVAILABLE = True
except ImportError:  # pragma: no cover
    limiter = None
    SLOWAPI_AVAILABLE = False
