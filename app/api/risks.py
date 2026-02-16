from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.dependencies import get_db
from app.models.enums import RiskSeverity, RiskStatus
from app.models.risk import Risk
from app.schemas.risk import RiskCreate, RiskRead, RiskUpdate
from app.services.risks import RiskService

router = APIRouter()


@router.post("", response_model=RiskRead)
def create_risk(
    payload: RiskCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Risk:
    return RiskService().create_risk(db, payload, user)


@router.get("", response_model=list[RiskRead])
def list_risks(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    severity: RiskSeverity | None = Query(default=None),
    status: RiskStatus | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Risk]:
    return RiskService().list_risks(
        db, user=user, severity=severity, status=status, limit=limit, offset=offset
    )


@router.get("/{risk_id}", response_model=RiskRead)
def get_risk(
    risk_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Risk:
    return RiskService().get_risk(db, risk_id, user)


@router.patch("/{risk_id}", response_model=RiskRead)
def update_risk(
    risk_id: UUID,
    payload: RiskUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> Risk:
    return RiskService().update_risk(db, risk_id, payload, user)


@router.delete("/{risk_id}")
def delete_risk(
    risk_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
) -> dict:
    RiskService().delete_risk(db, risk_id, user)
    return {"status": "deleted"}
