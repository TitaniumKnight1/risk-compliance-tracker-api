from datetime import UTC, datetime, timedelta

from app.core.security import hash_password
from app.models.enums import UserRole
from app.models.refresh_token import RefreshToken
from app.repositories.refresh_tokens import RefreshTokenRepository
from tests.utils import create_user


def test_refresh_token_repository_create_and_get(db_session):
    user = create_user(
        db_session,
        email="token-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    repo = RefreshTokenRepository()

    token = RefreshToken(
        user_id=user.id,
        jti="test-jti",
        expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    repo.create(db_session, token)

    fetched = repo.get_by_jti(db_session, "test-jti")
    assert fetched is not None
    assert fetched.user_id == user.id
