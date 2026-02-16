from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.enums import AuditAction


class AuditEventRead(BaseModel):
    id: UUID
    actor_id: UUID | None
    entity_type: str
    entity_id: UUID | None
    action: AuditAction
    meta: dict
    created_at: datetime

    model_config = {"from_attributes": True}
