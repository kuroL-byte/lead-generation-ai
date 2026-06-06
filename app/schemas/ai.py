from uuid import UUID

from pydantic import BaseModel, Field

from app.core.enums import AICategory


class ConversationMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant|system)$")
    content: str


class QualifyLeadRequest(BaseModel):
    lead_id: UUID
    conversation_messages: list[ConversationMessage] = []
    project_details: dict | None = None


class QualificationResult(BaseModel):
    score: int = Field(ge=0, le=100)
    category: AICategory
    budget: str | None = None
    preferred_location: str | None = None
    purchase_timeline: str | None = None
    intent_level: str
    qualification_reason: str
    recommended_next_action: str
    summary: str

