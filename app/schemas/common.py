from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class Paginated(BaseModel):
    items: list
    total: int
    limit: int
    offset: int


class Timestamped(ORMModel):
    id: UUID
    created_at: datetime
    updated_at: datetime | None = None

