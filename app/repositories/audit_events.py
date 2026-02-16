from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent
from app.models.enums import AuditAction


class AuditEventRepository:
    def create(self, db: Session, event: AuditEvent) -> AuditEvent:
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    def list(
        self,
        db: Session,
        *,
        actor_id: UUID | None,
        entity_type: str | None,
        action: AuditAction | None,
        limit: int,
        offset: int,
    ) -> list[AuditEvent]:
        query: Select[tuple[AuditEvent]] = select(AuditEvent)
        if actor_id is not None:
            query = query.where(AuditEvent.actor_id == actor_id)
        if entity_type is not None:
            query = query.where(AuditEvent.entity_type == entity_type)
        if action is not None:
            query = query.where(AuditEvent.action == action)

        query = query.order_by(AuditEvent.created_at.desc()).limit(limit).offset(offset)
        return list(db.scalars(query).all())
