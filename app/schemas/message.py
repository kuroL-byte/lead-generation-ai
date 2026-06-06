from uuid import UUID

from pydantic import BaseModel, Field

from app.core.enums import MessageChannel, MessageDirection
from app.schemas.common import Timestamped


class WhatsAppSendRequest(BaseModel):
    lead_id: UUID | None = None
    phone: str = Field(min_length=5, max_length=32)
    message: str = Field(min_length=1)


class MessageRead(Timestamped):
    lead_id: UUID | None
    phone: str
    channel: MessageChannel
    direction: MessageDirection
    body: str
    provider_message_id: str | None

