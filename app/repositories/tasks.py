from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.enums import TaskStatus
from app.models.task import Task


class TaskRepository:
    def get_by_id(self, db: Session, task_id: UUID) -> Task | None:
        return db.scalar(select(Task).where(Task.id == task_id))

    def create(self, db: Session, task: Task) -> Task:
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    def update(self, db: Session, task: Task) -> Task:
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    def list(
        self,
        db: Session,
        *,
        risk_id: UUID | None,
        status: TaskStatus | None,
        limit: int,
        offset: int,
    ) -> list[Task]:
        query: Select[tuple[Task]] = select(Task)
        if risk_id is not None:
            query = query.where(Task.risk_id == risk_id)
        if status is not None:
            query = query.where(Task.status == status)

        query = query.order_by(Task.created_at.desc()).limit(limit).offset(offset)
        return list(db.scalars(query).all())
