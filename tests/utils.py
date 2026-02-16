from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent
from app.models.control import Control
from app.models.enums import (
    AuditAction,
    ControlType,
    RiskSeverity,
    RiskStatus,
    TaskStatus,
    UserRole,
)
from app.models.evidence import Evidence
from app.models.risk import Risk
from app.models.task import Task
from app.models.user import User


def create_user(
    db_session: Session,
    *,
    email: str,
    hashed_password: str,
    role: UserRole,
    full_name: str = "Test User",
) -> User:
    user = User(
        email=email,
        full_name=full_name,
        hashed_password=hashed_password,
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def create_risk(
    db_session: Session,
    *,
    owner_id,
    title: str = "Risk A",
    severity: RiskSeverity = RiskSeverity.HIGH,
    status: RiskStatus = RiskStatus.OPEN,
) -> Risk:
    risk = Risk(
        title=title,
        description="Risk description",
        severity=severity,
        status=status,
        owner_id=owner_id,
    )
    db_session.add(risk)
    db_session.commit()
    db_session.refresh(risk)
    return risk


def create_control(
    db_session: Session,
    *,
    risk_id,
    title: str = "Control A",
    control_type: ControlType = ControlType.PREVENTIVE,
) -> Control:
    control = Control(
        risk_id=risk_id,
        title=title,
        description="Control description",
        control_type=control_type,
    )
    db_session.add(control)
    db_session.commit()
    db_session.refresh(control)
    return control


def create_evidence(
    db_session: Session,
    *,
    control_id,
    title: str = "Evidence A",
) -> Evidence:
    evidence = Evidence(
        control_id=control_id,
        title=title,
        description="Evidence description",
        url="https://example.com/evidence",
    )
    db_session.add(evidence)
    db_session.commit()
    db_session.refresh(evidence)
    return evidence


def create_task(
    db_session: Session,
    *,
    risk_id,
    title: str = "Task A",
    status: TaskStatus = TaskStatus.OPEN,
) -> Task:
    task = Task(
        risk_id=risk_id,
        title=title,
        description="Task description",
        status=status,
        due_date=datetime.now(UTC),
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    return task


def create_audit_event(
    db_session: Session,
    *,
    actor_id,
    entity_type: str,
    entity_id,
    action: AuditAction = AuditAction.CREATE,
) -> AuditEvent:
    event = AuditEvent(
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        meta={"source": "test"},
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event
