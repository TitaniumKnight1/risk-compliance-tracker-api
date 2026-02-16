from __future__ import annotations

from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.enums import AuditAction, RiskSeverity, RiskStatus, UserRole
from app.models.risk import Risk
from app.models.user import User
from app.repositories.risks import RiskRepository
from app.schemas.risk import RiskCreate, RiskUpdate
from app.services.audit import AuditService


class RiskService:
    def __init__(self) -> None:
        self.repository = RiskRepository()
        self.audit = AuditService()

    def create_risk(self, db: Session, data: RiskCreate, user: User) -> Risk:
        risk = Risk(
            title=data.title,
            description=data.description,
            severity=data.severity,
            status=data.status,
            owner_id=user.id,
        )
        created = self.repository.create(db, risk)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="risk",
            entity_id=cast(UUID, created.id),
            action=AuditAction.CREATE,
        )
        return created

    def list_risks(
        self,
        db: Session,
        *,
        user: User,
        severity: RiskSeverity | None,
        status: RiskStatus | None,
        limit: int,
        offset: int,
    ) -> list[Risk]:
        owner_id = None if user.role == UserRole.ADMIN else cast(UUID, user.id)
        return self.repository.list(
            db,
            owner_id=owner_id,
            severity=severity,
            status=status,
            limit=limit,
            offset=offset,
        )

    def get_risk(self, db: Session, risk_id: UUID, user: User) -> Risk:
        risk = self.repository.get_by_id(db, risk_id)
        if risk is None:
            raise AppException(
                status_code=404, error_code="risk_not_found", message="Risk not found"
            )
        self._ensure_access(risk, user)
        return risk

    def update_risk(self, db: Session, risk_id: UUID, data: RiskUpdate, user: User) -> Risk:
        risk = self.get_risk(db, risk_id, user)
        if data.title is not None:
            risk.title = data.title
        if data.description is not None:
            risk.description = data.description
        if data.severity is not None:
            risk.severity = data.severity
        if data.status is not None:
            risk.status = data.status

        updated = self.repository.update(db, risk)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="risk",
            entity_id=cast(UUID, updated.id),
            action=AuditAction.UPDATE,
        )
        return updated

    def delete_risk(self, db: Session, risk_id: UUID, user: User) -> None:
        risk = self.get_risk(db, risk_id, user)
        self.repository.delete(db, risk)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="risk",
            entity_id=cast(UUID, risk.id),
            action=AuditAction.DELETE,
        )

    def _ensure_access(self, risk: Risk, user: User) -> None:
        if user.role == UserRole.ADMIN:
            return
        if risk.owner_id != user.id:
            raise AppException(status_code=403, error_code="forbidden", message="Forbidden")
