from __future__ import annotations

from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.enums import AuditAction, UserRole
from app.models.evidence import Evidence
from app.models.risk import Risk
from app.models.user import User
from app.repositories.controls import ControlRepository
from app.repositories.evidence import EvidenceRepository
from app.repositories.risks import RiskRepository
from app.schemas.evidence import EvidenceCreate
from app.services.audit import AuditService


class EvidenceService:
    def __init__(self) -> None:
        self.evidence = EvidenceRepository()
        self.controls = ControlRepository()
        self.risks = RiskRepository()
        self.audit = AuditService()

    def create_evidence(
        self, db: Session, control_id: UUID, data: EvidenceCreate, user: User
    ) -> Evidence:
        control = self.controls.get_by_id(db, control_id)
        if control is None:
            raise AppException(
                status_code=404, error_code="control_not_found", message="Control not found"
            )

        risk = self._get_risk(db, cast(UUID, control.risk_id))
        self._ensure_access(risk, user)
        evidence = Evidence(
            control_id=control_id,
            title=data.title,
            description=data.description,
            url=data.url,
        )
        created = self.evidence.create(db, evidence)
        self.audit.record(
            db,
            actor_id=cast(UUID, user.id),
            entity_type="evidence",
            entity_id=cast(UUID, created.id),
            action=AuditAction.CREATE,
        )
        return created

    def list_evidence(
        self,
        db: Session,
        *,
        user: User,
        control_id: UUID | None,
        limit: int,
        offset: int,
    ) -> list[Evidence]:
        if user.role != UserRole.ADMIN and control_id is None:
            raise AppException(
                status_code=400,
                error_code="control_required",
                message="control_id required for non-admin",
            )

        items = self.evidence.list(db, control_id=control_id, limit=limit, offset=offset)
        if user.role == UserRole.ADMIN:
            return items

        return [item for item in items if item.control.risk.owner_id == user.id]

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
