from __future__ import annotations

from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import hash_password
from app.models.enums import AuditAction
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.user import UserCreate
from app.services.audit import AuditService


class UserService:
    def __init__(self) -> None:
        self.repository = UserRepository()
        self.audit = AuditService()

    def create_user(self, db: Session, data: UserCreate) -> User:
        existing = self.repository.get_by_email(db, data.email)
        if existing is not None:
            raise AppException(status_code=400, error_code="user_exists", message="User exists")

        user = User(
            email=data.email,
            full_name=data.full_name,
            role=data.role,
            hashed_password=hash_password(data.password),
        )
        created = self.repository.create(db, user)
        self.audit.record(
            db,
            actor_id=None,
            entity_type="user",
            entity_id=cast(UUID, created.id),
            action=AuditAction.CREATE,
        )
        return created
