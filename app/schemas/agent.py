from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import Timestamped


class AgentCreate(BaseModel):
    user_id: UUID | None = None
    name: str = Field(min_length=1, max_length=255)
    phone: str = Field(min_length=5, max_length=32)
    email: EmailStr
    active: bool = True


class AgentUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    active: bool | None = None


class AgentRead(Timestamped):
    user_id: UUID | None
    name: str
    phone: str
    email: EmailStr
    active: bool
    current_lead_count: int


class AssignLeadRequest(BaseModel):
    agent_id: UUID
    reason: str = "manual_override"

