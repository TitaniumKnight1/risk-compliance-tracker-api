import pytest

from app.core.exceptions import AppException
from app.core.security import hash_password
from app.models.enums import RiskSeverity, RiskStatus, TaskStatus, UserRole
from app.schemas.risk import RiskCreate
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.risks import RiskService
from app.services.tasks import TaskService
from tests.utils import create_user


def test_task_service_create_and_update(db_session):
    owner = create_user(
        db_session,
        email="task-owner@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    risk = RiskService().create_risk(
        db_session,
        RiskCreate(
            title="Risk T",
            description="Desc",
            severity=RiskSeverity.HIGH,
            status=RiskStatus.OPEN,
        ),
        owner,
    )

    service = TaskService()
    task = service.create_task(
        db_session,
        risk.id,
        TaskCreate(title="Task 1", description=None, status=TaskStatus.OPEN, due_date=None),
        owner,
    )
    updated = service.update_task(
        db_session,
        task.id,
        TaskUpdate(status=TaskStatus.DONE),
        owner,
    )

    assert updated.status == TaskStatus.DONE


def test_task_service_requires_risk_id_for_non_admin(db_session):
    user = create_user(
        db_session,
        email="task-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    service = TaskService()

    with pytest.raises(AppException):
        service.list_tasks(db_session, user=user, risk_id=None, status=None, limit=10, offset=0)
