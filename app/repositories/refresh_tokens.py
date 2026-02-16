from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:
    def create(self, db: Session, token: RefreshToken) -> RefreshToken:
        db.add(token)
        db.commit()
        db.refresh(token)
        return token

    def get_by_jti(self, db: Session, jti: str) -> RefreshToken | None:
        return db.scalar(select(RefreshToken).where(RefreshToken.jti == jti))

    def revoke(self, db: Session, token: RefreshToken) -> RefreshToken:
        db.add(token)
        db.commit()
        db.refresh(token)
        return token
