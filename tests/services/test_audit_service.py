from app.core.security import hash_password
from app.models.enums import AuditAction, UserRole
from app.services.audit import AuditService
from tests.utils import create_audit_event, create_user


def test_audit_service_record_and_list(db_session):
    user = create_user(
        db_session,
        email="audit-service@example.com",
        hashed_password=hash_password("Password123!"),
        role=UserRole.USER,
    )
    create_audit_event(
        db_session,
        actor_id=user.id,
        entity_type="risk",
        entity_id=None,
        action=AuditAction.CREATE,
    )

    service = AuditService()
    results = service.list_events(
        db_session,
        actor_id=user.id,
        entity_type="risk",
        action=AuditAction.CREATE,
        limit=10,
        offset=0,
    )

    assert len(results) == 1
    assert results[0].action == AuditAction.CREATE
