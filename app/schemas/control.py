from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import ControlType


class ControlCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    control_type: ControlType


class ControlUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    control_type: ControlType | None = None


class ControlRead(BaseModel):
    id: UUID
    risk_id: UUID
    title: str
    description: str | None
    control_type: ControlType
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
