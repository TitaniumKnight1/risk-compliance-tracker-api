from app.core.security import hash_password
from app.models.enums import TaskStatus, UserRole
from app.repositories.tasks import TaskRepository
from tests.utils import create_risk, create_task, create_user


def test_task_repository_list_filters(db_session):
    user = create_user(
        db_session,
        email="task-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    risk = create_risk(db_session, owner_id=user.id)
    create_task(db_session, risk_id=risk.id, status=TaskStatus.OPEN)
    create_task(db_session, risk_id=risk.id, status=TaskStatus.DONE)

    repo = TaskRepository()
    results = repo.list(
        db_session,
        risk_id=risk.id,
        status=TaskStatus.DONE,
        limit=10,
        offset=0,
    )

    assert len(results) == 1
    assert results[0].status == TaskStatus.DONE
