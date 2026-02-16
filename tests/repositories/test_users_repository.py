from app.core.security import hash_password
from app.models.enums import UserRole
from app.repositories.users import UserRepository
from tests.utils import create_user


def test_user_repository_get_by_email(db_session):
    user = create_user(
        db_session,
        email="repo-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    repo = UserRepository()

    fetched = repo.get_by_email(db_session, user.email)

    assert fetched is not None
    assert fetched.id == user.id


def test_user_repository_get_by_id(db_session):
    user = create_user(
        db_session,
        email="repo-user2@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    repo = UserRepository()

    fetched = repo.get_by_id(db_session, user.id)

    assert fetched is not None
    assert fetched.email == user.email
