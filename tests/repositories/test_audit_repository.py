from app.core.security import hash_password
from app.models.enums import AuditAction, UserRole
from app.repositories.audit_events import AuditEventRepository
from tests.utils import create_audit_event, create_user


def test_audit_repository_list_filters(db_session):
    user = create_user(
        db_session,
        email="audit-user@example.com",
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

    repo = AuditEventRepository()
    results = repo.list(
        db_session,
        actor_id=user.id,
        entity_type="risk",
        action=AuditAction.CREATE,
        limit=10,
        offset=0,
    )

    assert len(results) == 1
    assert results[0].actor_id == user.id
