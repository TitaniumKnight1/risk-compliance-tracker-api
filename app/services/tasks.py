from __future__ import annotations

from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.enums import AuditAction, TaskStatus, UserRole
from app.models.risk import Risk
from app.models.task import Task
from app.models.user import User
from app.repositories.risks import RiskRepository
from app.repositories.tasks import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.audit import AuditService


class TaskService:
    def __init__(self) -> None:
        self.tasks = TaskRepository()
        self.risks = RiskRepository()
        self.audit = AuditService()

    def create_task(self, db: Session, risk_id: UUID, data: TaskCreate, user: User) -> Task:
        risk = self._get_risk(db, risk_id)
        self._ensure_access(risk, user)
        task = Task(
            risk_id=risk_id,
            title=data.title,
            description=data.description,
            status=data.status,
            due_date=data.due_date,
        )
        created = self.tasks.create(db, task)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="task",
            entity_id=cast(UUID, created.id),
            action=AuditAction.CREATE,
        )
        return created

    def list_tasks(
        self,
        db: Session,
        *,
        user: User,
        risk_id: UUID | None,
        status: TaskStatus | None,
        limit: int,
        offset: int,
    ) -> list[Task]:
        if user.role != UserRole.ADMIN and risk_id is None:
            raise AppException(
                status_code=400,
                error_code="risk_required",
                message="risk_id required for non-admin",
            )

        tasks = self.tasks.list(db, risk_id=risk_id, status=status, limit=limit, offset=offset)
        if user.role == UserRole.ADMIN:
            return tasks

        return [task for task in tasks if task.risk.owner_id == user.id]

    def update_task(self, db: Session, task_id: UUID, data: TaskUpdate, user: User) -> Task:
        task = self.tasks.get_by_id(db, task_id)
        if task is None:
            raise AppException(
                status_code=404, error_code="task_not_found", message="Task not found"
            )

        self._ensure_access(task.risk, user)
        if data.title is not None:
            task.title = data.title
        if data.description is not None:
            task.description = data.description
        if data.status is not None:
            task.status = data.status
        if data.due_date is not None:
            task.due_date = data.due_date

        updated = self.tasks.update(db, task)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="task",
            entity_id=cast(UUID, updated.id),
            action=AuditAction.UPDATE,
        )
        return updated

    def _get_risk(self, db: Session, risk_id: UUID) -> Risk:
        risk = self.risks.get_by_id(db, risk_id)
        if risk is None:
            raise AppException(
                status_code=404, error_code="risk_not_found", message="Risk not found"
            )
        return risk

    def _ensure_access(self, risk: Risk, user: User) -> None:
        if user.role == UserRole.ADMIN:
            return
        if risk.owner_id != user.id:
            raise AppException(status_code=403, error_code="forbidden", message="Forbidden")
