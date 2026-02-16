from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import RiskSeverity, RiskStatus


class RiskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    severity: RiskSeverity
    status: RiskStatus = RiskStatus.OPEN


class RiskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    severity: RiskSeverity | None = None
    status: RiskStatus | None = None


class RiskRead(BaseModel):
    id: UUID
    title: str
    description: str | None
    severity: RiskSeverity
    status: RiskStatus
    owner_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
