from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.enums import FollowUpStatus
from app.schemas.common import Timestamped


class FollowUpCreate(BaseModel):
    lead_id: UUID
    message: str = Field(min_length=1)
    scheduled_time: datetime


class FollowUpUpdate(BaseModel):
    message: str | None = None
    scheduled_time: datetime | None = None
    status: FollowUpStatus | None = None


class FollowUpRead(Timestamped):
    lead_id: UUID
    message: str
    scheduled_time: datetime
    status: FollowUpStatus
    sent_at: datetime | None

