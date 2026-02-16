from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.dependencies import get_db
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceCreate, EvidenceRead
from app.services.evidence import EvidenceService

router = APIRouter()


@router.post("/controls/{control_id}/evidence", response_model=EvidenceRead)
def create_evidence(
    control_id: UUID,
    payload: EvidenceCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Evidence:
    return EvidenceService().create_evidence(db, control_id, payload, user)


@router.get("", response_model=list[EvidenceRead])
def list_evidence(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    control_id: UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Evidence]:
    return EvidenceService().list_evidence(
        db,
        user=user,
        control_id=control_id,
        limit=limit,
        offset=offset,
    )
