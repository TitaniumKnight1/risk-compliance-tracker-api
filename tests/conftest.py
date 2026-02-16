import os
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.security import hash_password
from app.db.base import Base
from app.db.dependencies import get_db
from app.main import create_app
from app.models.enums import UserRole
from app.models.user import User


def _get_test_database_url() -> str:
    return (
        os.getenv("TEST_DATABASE_URL")
        or os.getenv("DATABASE_URL")
        or "postgresql+psycopg://app:app@localhost:5432/app_test"
    )


@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(_get_test_database_url(), pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def db_session(db_engine):
    connection = db_engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(
        bind=connection, autoflush=False, autocommit=False, expire_on_commit=False
    )
    session: Session = SessionLocal()
    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def _restart_savepoint(sess, trans):
        parent = trans._parent
        if trans.nested and parent is not None and not parent.nested:
            sess.begin_nested()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session):
    app = create_app()

    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    client = TestClient(app)
    try:
        yield client
    finally:
        app.dependency_overrides.clear()


def _create_user(db_session: Session, email: str, password: str, role: UserRole) -> User:
    user = User(
        email=email,
        full_name="Test User",
        hashed_password=hash_password(password),
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def admin_user(db_session):
    return _create_user(db_session, "admin@example.com", "AdminPass123!", UserRole.ADMIN)


@pytest.fixture()
def regular_user(db_session):
    return _create_user(db_session, "user@example.com", "UserPass123!", UserRole.USER)


@pytest.fixture()
def admin_token(client, admin_user):
    response = client.post(
        "/auth/login",
        data={"username": admin_user.email, "password": "AdminPass123!"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def user_token(client, regular_user):
    response = client.post(
        "/auth/login",
        data={"username": regular_user.email, "password": "UserPass123!"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def refresh_token(client, regular_user):
    response = client.post(
        "/auth/login",
        data={"username": regular_user.email, "password": "UserPass123!"},
    )
    assert response.status_code == 200
    return response.json()["refresh_token"]


@pytest.fixture()
def future_datetime():
    return datetime.now(UTC) + timedelta(days=7)
