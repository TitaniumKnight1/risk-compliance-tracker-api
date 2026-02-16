from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.dependencies import get_db
from app.models.enums import TaskStatus
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.tasks import TaskService

router = APIRouter()


@router.post("/risks/{risk_id}/tasks", response_model=TaskRead)
def create_task(
    risk_id: UUID,
    payload: TaskCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Task:
    return TaskService().create_task(db, risk_id, payload, user)


@router.get("", response_model=list[TaskRead])
def list_tasks(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    risk_id: UUID | None = Query(default=None),
    status: TaskStatus | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Task]:
    return TaskService().list_tasks(
        db,
        user=user,
        risk_id=risk_id,
        status=status,
        limit=limit,
        offset=offset,
    )


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Task:
    return TaskService().update_task(db, task_id, payload, user)
