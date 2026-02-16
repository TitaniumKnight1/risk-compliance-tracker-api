from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.exceptions import AppException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str) -> str:
    expires_delta = timedelta(minutes=settings.access_token_expires_minutes)
    return _create_token(subject, expires_delta, token_type="access")


def create_refresh_token(subject: str, jti: str) -> str:
    expires_delta = timedelta(days=settings.refresh_token_expires_days)
    return _create_token(subject, expires_delta, token_type="refresh", jti=jti)


def _create_token(
    subject: str,
    expires_delta: timedelta,
    token_type: str,
    jti: str | None = None,
) -> str:
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "exp": now + expires_delta,
        "iat": now,
    }
    if jti is not None:
        payload["jti"] = jti

    secret = settings.jwt_secret_key if token_type == "access" else settings.jwt_refresh_secret_key
    return jwt.encode(payload, secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str, token_type: str) -> dict[str, Any]:
    secret = settings.jwt_secret_key if token_type == "access" else settings.jwt_refresh_secret_key
    try:
        payload = jwt.decode(token, secret, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise AppException(
            status_code=401,
            error_code="invalid_token",
            message="Invalid token",
        ) from exc

    if payload.get("type") != token_type:
        raise AppException(
            status_code=401,
            error_code="invalid_token",
            message="Invalid token type",
        )

    return payload


def new_jti() -> str:
    return str(uuid4())
