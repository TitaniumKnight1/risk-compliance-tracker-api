import pytest

from app.core.exceptions import AppException
from app.core.security import hash_password
from app.models.enums import ControlType, RiskSeverity, RiskStatus, UserRole
from app.schemas.control import ControlCreate
from app.schemas.evidence import EvidenceCreate
from app.schemas.risk import RiskCreate
from app.services.controls import ControlService
from app.services.evidence import EvidenceService
from app.services.risks import RiskService
from tests.utils import create_user


def test_evidence_service_create_and_list(db_session):
    owner = create_user(
        db_session,
        email="evidence-owner@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    risk = RiskService().create_risk(
        db_session,
        RiskCreate(
            title="Risk E",
            description="Desc",
            severity=RiskSeverity.MEDIUM,
            status=RiskStatus.OPEN,
        ),
        owner,
    )
    control = ControlService().create_control(
        db_session,
        risk.id,
        ControlCreate(title="Control E", description=None, control_type=ControlType.DETECTIVE),
        owner,
    )

    service = EvidenceService()
    evidence = service.create_evidence(
        db_session,
        control.id,
        EvidenceCreate(title="Evidence 1", description=None, url=None),
        owner,
    )
    assert evidence.control_id == control.id

    results = service.list_evidence(
        db_session, user=owner, control_id=control.id, limit=10, offset=0
    )
    assert len(results) == 1


def test_evidence_service_requires_control_id_for_non_admin(db_session):
    user = create_user(
        db_session,
        email="evidence-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    service = EvidenceService()

    with pytest.raises(AppException):
        service.list_evidence(db_session, user=user, control_id=None, limit=10, offset=0)
