from app.core.security import hash_password
from app.models.enums import RiskSeverity, RiskStatus, UserRole
from app.repositories.risks import RiskRepository
from tests.utils import create_risk, create_user


def test_risk_repository_list_filters(db_session):
    user = create_user(
        db_session,
        email="risk-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    create_risk(db_session, owner_id=user.id, severity=RiskSeverity.HIGH)
    create_risk(db_session, owner_id=user.id, severity=RiskSeverity.LOW)

    repo = RiskRepository()
    results = repo.list(
        db_session,
        owner_id=user.id,
        severity=RiskSeverity.HIGH,
        status=RiskStatus.OPEN,
        limit=10,
        offset=0,
    )

    assert len(results) == 1
    assert results[0].severity == RiskSeverity.HIGH
