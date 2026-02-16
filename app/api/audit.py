from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import require_role
from app.db.dependencies import get_db
from app.models.audit_event import AuditEvent
from app.models.enums import AuditAction, UserRole
from app.schemas.audit import AuditEventRead
from app.services.audit import AuditService

router = APIRouter()


@router.get("", response_model=list[AuditEventRead])
def list_audit_events(
    db: Session = Depends(get_db),
    actor_id: UUID | None = Query(default=None),
    entity_type: str | None = Query(default=None),
    action: AuditAction | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user=Depends(require_role(UserRole.ADMIN)),
) -> list[AuditEvent]:
    return AuditService().list_events(
        db,
        actor_id=actor_id,
        entity_type=entity_type,
        action=action,
        limit=limit,
        offset=offset,
    )
