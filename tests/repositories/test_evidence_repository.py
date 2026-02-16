from app.core.security import hash_password
from app.models.enums import UserRole
from app.repositories.evidence import EvidenceRepository
from tests.utils import create_control, create_evidence, create_risk, create_user


def test_evidence_repository_list_filters(db_session):
    user = create_user(
        db_session,
        email="evidence-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    risk = create_risk(db_session, owner_id=user.id)
    control = create_control(db_session, risk_id=risk.id)
    create_evidence(db_session, control_id=control.id)

    repo = EvidenceRepository()
    results = repo.list(db_session, control_id=control.id, limit=10, offset=0)

    assert len(results) == 1
    assert results[0].control_id == control.id
