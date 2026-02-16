from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class EvidenceCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    url: str | None = None


class EvidenceRead(BaseModel):
    id: UUID
    control_id: UUID
    title: str
    description: str | None
    url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
