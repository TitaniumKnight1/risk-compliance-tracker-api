from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.control import Control
from app.models.enums import ControlType


class ControlRepository:
    def get_by_id(self, db: Session, control_id: UUID) -> Control | None:
        return db.scalar(select(Control).where(Control.id == control_id))

    def create(self, db: Session, control: Control) -> Control:
        db.add(control)
        db.commit()
        db.refresh(control)
        return control

    def update(self, db: Session, control: Control) -> Control:
        db.add(control)
        db.commit()
        db.refresh(control)
        return control

    def list(
        self,
        db: Session,
        *,
        risk_id: UUID | None,
        control_type: ControlType | None,
        limit: int,
        offset: int,
    ) -> list[Control]:
        query: Select[tuple[Control]] = select(Control)
        if risk_id is not None:
            query = query.where(Control.risk_id == risk_id)
        if control_type is not None:
            query = query.where(Control.control_type == control_type)

        query = query.order_by(Control.created_at.desc()).limit(limit).offset(offset)
        return list(db.scalars(query).all())
