from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import Timestamped


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    location: str | None = None
    price_range: str | None = None
    brochure_url: str | None = None
    active: bool = True


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    location: str | None = None
    price_range: str | None = None
    brochure_url: str | None = None
    active: bool | None = None


class ProjectRead(Timestamped):
    id: UUID
    name: str
    description: str | None
    location: str | None
    price_range: str | None
    brochure_url: str | None
    active: bool

