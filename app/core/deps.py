from __future__ import annotations

from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import decode_token
from app.db.dependencies import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.users import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    payload = decode_token(token, token_type="access")
    subject = payload.get("sub")
    if subject is None:
        raise AppException(status_code=401, error_code="invalid_token", message="Invalid token")

    user_id = UUID(subject)
    user = UserRepository().get_by_id(db, user_id)
    if user is None or not user.is_active:
        raise AppException(status_code=401, error_code="invalid_user", message="User not found")

    return user


def require_role(required_role: UserRole):
    def _role_dependency(user: User = Depends(get_current_user)) -> User:
        if user.role != required_role:
            raise AppException(status_code=403, error_code="forbidden", message="Forbidden")
        return user

    return _role_dependency
