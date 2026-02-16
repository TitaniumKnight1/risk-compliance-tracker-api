from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.enums import RiskSeverity, RiskStatus
from app.models.risk import Risk


class RiskRepository:
    def get_by_id(self, db: Session, risk_id: UUID) -> Risk | None:
        return db.scalar(select(Risk).where(Risk.id == risk_id))

    def create(self, db: Session, risk: Risk) -> Risk:
        db.add(risk)
        db.commit()
        db.refresh(risk)
        return risk

    def update(self, db: Session, risk: Risk) -> Risk:
        db.add(risk)
        db.commit()
        db.refresh(risk)
        return risk

    def delete(self, db: Session, risk: Risk) -> None:
        db.delete(risk)
        db.commit()

    def list(
        self,
        db: Session,
        *,
        owner_id: UUID | None,
        severity: RiskSeverity | None,
        status: RiskStatus | None,
        limit: int,
        offset: int,
    ) -> list[Risk]:
        query: Select[tuple[Risk]] = select(Risk)
        if owner_id is not None:
            query = query.where(Risk.owner_id == owner_id)
        if severity is not None:
            query = query.where(Risk.severity == severity)
        if status is not None:
            query = query.where(Risk.status == status)

        query = query.order_by(Risk.created_at.desc()).limit(limit).offset(offset)
        return list(db.scalars(query).all())
