from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.token import RefreshTokenRequest, TokenPair
from app.schemas.user import UserRead
from app.services.auth import AuthService

router = APIRouter()


@router.post("/login", response_model=TokenPair)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> TokenPair:
    return AuthService().login(db, form_data.username, form_data.password)


@router.post("/refresh", response_model=TokenPair)
def refresh(
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db),
) -> TokenPair:
    return AuthService().refresh(db, payload.refresh_token)


@router.get("/me", response_model=UserRead)
def read_me(user=Depends(get_current_user)) -> User:
    return user
