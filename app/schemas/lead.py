from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.core.enums import AICategory, LeadSource, LeadStatus
from app.schemas.common import Timestamped


class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    phone: str = Field(min_length=5, max_length=32)
    email: EmailStr | None = None
    source: LeadSource = LeadSource.MANUAL
    project_id: UUID | None = None
    budget: str | None = None
    preferred_location: str | None = None
    purchase_timeline: str | None = None


class LeadUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    source: LeadSource | None = None
    project_id: UUID | None = None
    budget: str | None = None
    preferred_location: str | None = None
    purchase_timeline: str | None = None
    status: LeadStatus | None = None
    assigned_agent_id: UUID | None = None


class LeadRead(Timestamped):
    name: str
    phone: str
    email: EmailStr | None
    source: LeadSource
    project_id: UUID | None
    budget: str | None
    preferred_location: str | None
    purchase_timeline: str | None
    status: LeadStatus
    ai_score: float | None
    ai_category: AICategory | None
    ai_summary: str | None
    qualification_reason: str | None
    assigned_agent_id: UUID | None


class LeadList(BaseModel):
    items: list[LeadRead]
    total: int
    limit: int
    offset: int


class LeadFilters(BaseModel):
    source: LeadSource | None = None
    status: LeadStatus | None = None
    agent_id: UUID | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    search: str | None = None

