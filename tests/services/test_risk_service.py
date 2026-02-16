import pytest

from app.core.exceptions import AppException
from app.core.security import hash_password
from app.models.enums import RiskSeverity, RiskStatus, UserRole
from app.schemas.risk import RiskCreate, RiskUpdate
from app.services.risks import RiskService
from tests.utils import create_user


def test_risk_service_crud_and_access(db_session):
    owner = create_user(
        db_session,
        email="risk-owner@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    other = create_user(
        db_session,
        email="risk-other@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    service = RiskService()

    risk = service.create_risk(
        db_session,
        RiskCreate(
            title="Risk 1",
            description="Desc",
            severity=RiskSeverity.HIGH,
            status=RiskStatus.OPEN,
        ),
        owner,
    )

    updated = service.update_risk(
        db_session,
        risk.id,
        RiskUpdate(status=RiskStatus.MITIGATED),
        owner,
    )
    assert updated.status == RiskStatus.MITIGATED

    with pytest.raises(AppException):
        service.get_risk(db_session, risk.id, other)

    service.delete_risk(db_session, risk.id, owner)
    with pytest.raises(AppException):
        service.get_risk(db_session, risk.id, owner)
