import pytest

from app.core.exceptions import AppException
from app.core.security import decode_token, hash_password
from app.models.enums import UserRole
from app.services.auth import AuthService
from tests.utils import create_user


def test_auth_service_login_and_refresh(db_session):
    create_user(
        db_session,
        email="auth-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    service = AuthService()

    tokens = service.login(db_session, "auth-user@example.com", "Password123!")
    assert tokens.access_token
    assert tokens.refresh_token

    refreshed = service.refresh(db_session, tokens.refresh_token)
    assert refreshed.access_token


def test_auth_service_invalid_login(db_session):
    service = AuthService()
    with pytest.raises(AppException):
        service.login(db_session, "missing@example.com", "Password123!")


def test_auth_service_decode_refresh_token(db_session):
    create_user(
        db_session,
        email="refresh-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    service = AuthService()

    tokens = service.login(db_session, "refresh-user@example.com", "Password123!")
    payload = decode_token(tokens.refresh_token, token_type="refresh")

    assert payload["type"] == "refresh"
