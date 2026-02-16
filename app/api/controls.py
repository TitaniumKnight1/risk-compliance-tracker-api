from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.dependencies import get_db
from app.models.control import Control
from app.models.enums import ControlType
from app.schemas.control import ControlCreate, ControlRead, ControlUpdate
from app.services.controls import ControlService

router = APIRouter()


@router.post("/risks/{risk_id}/controls", response_model=ControlRead)
def create_control(
    risk_id: UUID,
    payload: ControlCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Control:
    return ControlService().create_control(db, risk_id, payload, user)


@router.get("", response_model=list[ControlRead])
def list_controls(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    risk_id: UUID | None = Query(default=None),
    control_type: ControlType | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Control]:
    return ControlService().list_controls(
        db,
        user=user,
        risk_id=risk_id,
        control_type=control_type,
        limit=limit,
        offset=offset,
    )


@router.patch("/{control_id}", response_model=ControlRead)
def update_control(
    control_id: UUID,
    payload: ControlUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Control:
    return ControlService().update_control(db, control_id, payload, user)
