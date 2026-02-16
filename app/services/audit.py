from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent
from app.models.enums import AuditAction
from app.repositories.audit_events import AuditEventRepository


class AuditService:
    def __init__(self) -> None:
        self.repository = AuditEventRepository()

    def record(
        self,
        db: Session,
        *,
        actor_id: UUID | None,
        entity_type: str,
        entity_id: UUID | None,
        action: AuditAction,
        metadata: dict | None = None,
    ) -> AuditEvent:
        event = AuditEvent(
            actor_id=actor_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            meta=metadata or {},
        )
        return self.repository.create(db, event)

    def list_events(
        self,
        db: Session,
        *,
        actor_id: UUID | None,
        entity_type: str | None,
        action: AuditAction | None,
        limit: int,
        offset: int,
    ) -> list[AuditEvent]:
        return self.repository.list(
            db,
            actor_id=actor_id,
            entity_type=entity_type,
            action=action,
            limit=limit,
            offset=offset,
        )
