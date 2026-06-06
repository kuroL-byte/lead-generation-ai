from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.core.enums import SiteVisitStatus
from app.schemas.common import Timestamped


class SiteVisitCreate(BaseModel):
    lead_id: UUID
    agent_id: UUID | None = None
    project_id: UUID | None = None
    visit_datetime: datetime
    notes: str | None = None


class SiteVisitUpdate(BaseModel):
    agent_id: UUID | None = None
    project_id: UUID | None = None
    visit_datetime: datetime | None = None
    status: SiteVisitStatus | None = None
    notes: str | None = None


class SiteVisitRead(Timestamped):
    lead_id: UUID
    agent_id: UUID | None
    project_id: UUID | None
    visit_datetime: datetime
    status: SiteVisitStatus
    notes: str | None
    google_calendar_event_id: str | None

