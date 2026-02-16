from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.evidence import Evidence


class EvidenceRepository:
    def create(self, db: Session, evidence: Evidence) -> Evidence:
        db.add(evidence)
        db.commit()
        db.refresh(evidence)
        return evidence

    def list(
        self,
        db: Session,
        *,
        control_id: UUID | None,
        limit: int,
        offset: int,
    ) -> list[Evidence]:
        query: Select[tuple[Evidence]] = select(Evidence)
        if control_id is not None:
            query = query.where(Evidence.control_id == control_id)

        query = query.order_by(Evidence.created_at.desc()).limit(limit).offset(offset)
        return list(db.scalars(query).all())

    def get_by_id(self, db: Session, evidence_id: UUID) -> Evidence | None:
        return db.scalar(select(Evidence).where(Evidence.id == evidence_id))
