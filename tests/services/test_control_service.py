import pytest

from app.core.exceptions import AppException
from app.core.security import hash_password
from app.models.enums import ControlType, RiskSeverity, RiskStatus, UserRole
from app.schemas.control import ControlCreate, ControlUpdate
from app.schemas.risk import RiskCreate
from app.services.controls import ControlService
from app.services.risks import RiskService
from tests.utils import create_user


def test_control_service_create_and_update(db_session):
    owner = create_user(
        db_session,
        email="control-owner@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    risk_service = RiskService()
    risk = risk_service.create_risk(
        db_session,
        RiskCreate(
            title="Risk C",
            description="Desc",
            severity=RiskSeverity.LOW,
            status=RiskStatus.OPEN,
        ),
        owner,
    )

    service = ControlService()
    control = service.create_control(
        db_session,
        risk.id,
        ControlCreate(title="Control 1", description=None, control_type=ControlType.PREVENTIVE),
        owner,
    )

    updated = service.update_control(
        db_session,
        control.id,
        ControlUpdate(title="Control 2"),
        owner,
    )
    assert updated.title == "Control 2"


def test_control_service_requires_risk_id_for_non_admin(db_session):
    user = create_user(
        db_session,
        email="control-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    service = ControlService()

    with pytest.raises(AppException):
        service.list_controls(
            db_session,
            user=user,
            risk_id=None,
            control_type=None,
            limit=10,
            offset=0,
        )
