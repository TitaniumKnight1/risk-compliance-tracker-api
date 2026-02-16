from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    new_jti,
    verify_password,
)
from app.models.enums import AuditAction
from app.models.refresh_token import RefreshToken
from app.repositories.refresh_tokens import RefreshTokenRepository
from app.repositories.users import UserRepository
from app.schemas.token import TokenPair
from app.services.audit import AuditService


class AuthService:
    def __init__(self) -> None:
        self.users = UserRepository()
        self.refresh_tokens = RefreshTokenRepository()
        self.audit = AuditService()

    def authenticate_user(self, db: Session, email: str, password: str):
        user = self.users.get_by_email(db, email)
        if user is None or not user.is_active:
            raise AppException(
                status_code=401, error_code="invalid_credentials", message="Invalid login"
            )

        if not verify_password(password, user.hashed_password):
            raise AppException(
                status_code=401, error_code="invalid_credentials", message="Invalid login"
            )

        return user

    def login(self, db: Session, email: str, password: str) -> TokenPair:
        user = self.authenticate_user(db, email, password)
        tokens = self._issue_tokens(db, user_id=str(user.id))
        user_id = cast(UUID, user.id)
        self.audit.record(
            db,
            actor_id=user_id,
            entity_type="user",
            entity_id=user_id,
            action=AuditAction.LOGIN,
        )
        return tokens

    def refresh(self, db: Session, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token, token_type="refresh")
        jti = payload.get("jti")
        subject = payload.get("sub")
        if jti is None or subject is None:
            raise AppException(status_code=401, error_code="invalid_token", message="Invalid token")

        token_record = self.refresh_tokens.get_by_jti(db, jti)
        if token_record is None or token_record.revoked_at is not None:
            raise AppException(
                status_code=401, error_code="invalid_token", message="Refresh revoked"
            )

        if token_record.expires_at <= datetime.now(UTC):
            raise AppException(
                status_code=401, error_code="invalid_token", message="Refresh expired"
            )

        token_record.revoked_at = datetime.now(UTC)
        self.refresh_tokens.revoke(db, token_record)

        tokens = self._issue_tokens(db, user_id=subject)
        actor_id = cast(UUID, token_record.user_id)
        self.audit.record(
            db,
            actor_id=actor_id,
            entity_type="user",
            entity_id=actor_id,
            action=AuditAction.REFRESH,
        )
        return tokens

    def _issue_tokens(self, db: Session, user_id: str) -> TokenPair:
        access_token = create_access_token(user_id)
        jti = new_jti()
        refresh_token = create_refresh_token(user_id, jti)

        expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expires_days)
        token_record = RefreshToken(user_id=user_id, jti=jti, expires_at=expires_at)
        self.refresh_tokens.create(db, token_record)

        return TokenPair(access_token=access_token, refresh_token=refresh_token)
