"""Security utilities: Argon2 password hashing, JWT tokens, and reset tokens."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

password_hasher = PasswordHash.recommended()


def validate_secret_key(secret_key: str, is_production: bool) -> None:
    """Reject insecure placeholder secrets in production mode."""
    if not is_production:
        return
    insecure_markers = ("CHANGE_ME", "dev-only-insecure")
    if len(secret_key) < 32 or any(marker in secret_key for marker in insecure_markers):
        raise ValueError(
            "SECRET_KEY must be a strong random value of at least 32 characters in production."
        )


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2."""
    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its stored Argon2 hash."""
    try:
        return password_hasher.verify(plain_password, hashed_password)
    except Exception:
        return False


def create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a signed JWT token."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
        "jti": secrets.token_hex(16),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(user_id: int, email: str, role: str) -> str:
    """Issue a short-lived access JWT."""
    settings = get_settings()
    return create_token(
        subject=str(user_id),
        token_type="access",
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        extra_claims={"email": email, "role": role},
    )


def create_refresh_token(user_id: int) -> str:
    """Issue a longer-lived refresh JWT."""
    settings = get_settings()
    return create_token(
        subject=str(user_id),
        token_type="refresh",
        expires_delta=timedelta(days=settings.refresh_token_expire_days),
    )


def decode_token(token: str, expected_type: str | None = None) -> dict[str, Any]:
    """Decode and validate a JWT token, raising ValueError on any failure."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise ValueError("Invalid or expired authentication token.") from exc

    if expected_type and payload.get("type") != expected_type:
        raise ValueError(f"Invalid token type; expected '{expected_type}'.")
    if not payload.get("sub"):
        raise ValueError("Token missing subject claim.")
    return payload


def generate_reset_token() -> tuple[str, str]:
    """Return (raw_token, sha256_hex_hash) for single-use password resets."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_reset_token(raw)


def hash_reset_token(raw_token: str) -> str:
    """Hash a raw reset token before DB lookup or storage."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
