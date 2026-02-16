from app.core.security import hash_password
from app.models.enums import ControlType, UserRole
from app.repositories.controls import ControlRepository
from tests.utils import create_control, create_risk, create_user


def test_control_repository_list_filters(db_session):
    user = create_user(
        db_session,
        email="control-user@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    risk = create_risk(db_session, owner_id=user.id)
    create_control(db_session, risk_id=risk.id, control_type=ControlType.PREVENTIVE)
    create_control(db_session, risk_id=risk.id, control_type=ControlType.DETECTIVE)

    repo = ControlRepository()
    results = repo.list(
        db_session,
        risk_id=risk.id,
        control_type=ControlType.DETECTIVE,
        limit=10,
        offset=0,
    )

    assert len(results) == 1
    assert results[0].control_type == ControlType.DETECTIVE
