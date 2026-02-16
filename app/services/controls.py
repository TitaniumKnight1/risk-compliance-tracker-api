from __future__ import annotations

from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.control import Control
from app.models.enums import AuditAction, ControlType, UserRole
from app.models.risk import Risk
from app.models.user import User
from app.repositories.controls import ControlRepository
from app.repositories.risks import RiskRepository
from app.schemas.control import ControlCreate, ControlUpdate
from app.services.audit import AuditService


class ControlService:
    def __init__(self) -> None:
        self.controls = ControlRepository()
        self.risks = RiskRepository()
        self.audit = AuditService()

    def create_control(
        self, db: Session, risk_id: UUID, data: ControlCreate, user: User
    ) -> Control:
        risk = self._get_risk(db, risk_id)
        self._ensure_access(risk, user)
        control = Control(
            risk_id=risk_id,
            title=data.title,
            description=data.description,
            control_type=data.control_type,
        )
        created = self.controls.create(db, control)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="control",
            entity_id=cast(UUID, created.id),
            action=AuditAction.CREATE,
        )
        return created

    def list_controls(
        self,
        db: Session,
        *,
        user: User,
        risk_id: UUID | None,
        control_type: ControlType | None,
        limit: int,
        offset: int,
    ) -> list[Control]:
        if user.role != UserRole.ADMIN and risk_id is None:
            raise AppException(
                status_code=400,
                error_code="risk_required",
                message="risk_id required for non-admin",
            )

        controls = self.controls.list(
            db, risk_id=risk_id, control_type=control_type, limit=limit, offset=offset
        )
        if user.role == UserRole.ADMIN:
            return controls

        return [control for control in controls if control.risk.owner_id == user.id]

    def update_control(
        self, db: Session, control_id: UUID, data: ControlUpdate, user: User
    ) -> Control:
        control = self.controls.get_by_id(db, control_id)
        if control is None:
            raise AppException(
                status_code=404, error_code="control_not_found", message="Control not found"
            )

        self._ensure_access(control.risk, user)
        if data.title is not None:
            control.title = data.title
        if data.description is not None:
            control.description = data.description
        if data.control_type is not None:
            control.control_type = data.control_type

        updated = self.controls.update(db, control)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="control",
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
