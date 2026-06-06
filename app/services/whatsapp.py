from abc import ABC, abstractmethod

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums import MessageDirection
from app.models.lead import Lead
from app.models.message import Message


class WhatsAppProvider(ABC):
    @abstractmethod
    def send_text(self, phone: str, message: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def send_template(self, phone: str, template_name: str, variables: dict) -> str:
        raise NotImplementedError


class MockWhatsAppProvider(WhatsAppProvider):
    def send_text(self, phone: str, message: str) -> str:
        return f"mock-wa-{abs(hash((phone, message))) % 1000000}"

    def send_template(self, phone: str, template_name: str, variables: dict) -> str:
        return f"mock-wa-template-{template_name}-{abs(hash(phone)) % 1000000}"


class MetaWhatsAppProvider(WhatsAppProvider):
    def send_text(self, phone: str, message: str) -> str:
        if not settings.whatsapp_access_token or not settings.whatsapp_phone_number_id:
            return MockWhatsAppProvider().send_text(phone, message)
        response = httpx.post(
            f"https://graph.facebook.com/v20.0/{settings.whatsapp_phone_number_id}/messages",
            headers={"Authorization": f"Bearer {settings.whatsapp_access_token}"},
            json={
                "messaging_product": "whatsapp",
                "to": phone,
                "type": "text",
                "text": {"body": message},
            },
            timeout=20,
        )
        response.raise_for_status()
        return response.json()["messages"][0]["id"]

    def send_template(self, phone: str, template_name: str, variables: dict) -> str:
        if not settings.whatsapp_access_token or not settings.whatsapp_phone_number_id:
            return MockWhatsAppProvider().send_template(phone, template_name, variables)
        components = [
            {
                "type": "body",
                "parameters": [{"type": "text", "text": str(v)} for v in variables.values()],
            }
        ]
        response = httpx.post(
            f"https://graph.facebook.com/v20.0/{settings.whatsapp_phone_number_id}/messages",
            headers={"Authorization": f"Bearer {settings.whatsapp_access_token}"},
            json={
                "messaging_product": "whatsapp",
                "to": phone,
                "type": "template",
                "template": {
                    "name": template_name,
                    "language": {"code": "en"},
                    "components": components,
                },
            },
            timeout=20,
        )
        response.raise_for_status()
        return response.json()["messages"][0]["id"]


def get_whatsapp_provider() -> WhatsAppProvider:
    if settings.whatsapp_access_token and settings.whatsapp_phone_number_id:
        return MetaWhatsAppProvider()
    return MockWhatsAppProvider()


def default_welcome_message(name: str, project_name: str = "our project") -> str:
    return (
        f"Hi {name},\n\n"
        f"Thank you for your interest in {project_name}.\n\n"
        "May I know:\n\n"
        "1. Your budget range?\n"
        "2. Preferred location?\n"
        "3. When are you planning to purchase?"
    )


def store_outbound(db: Session, *, phone: str, body: str, lead_id: str | None, provider_id: str) -> Message:
    msg = Message(
        phone=phone,
        body=body,
        lead_id=lead_id,
        provider_message_id=provider_id,
        direction=MessageDirection.OUTBOUND,
    )
    db.add(msg)
    return msg


def store_inbound(
    db: Session,
    *,
    phone: str,
    body: str,
    provider_id: str | None = None,
    provider_message_id: str | None = None,
) -> Message:
    lead = db.scalars(select(Lead).where(Lead.phone == phone).order_by(Lead.created_at.desc())).first()
    msg = Message(
        phone=phone,
        body=body,
        lead_id=lead.id if lead else None,
        provider_message_id=provider_id or provider_message_id,
        direction=MessageDirection.INBOUND,
    )
    db.add(msg)
    return msg


def parse_webhook_messages(payload: dict) -> list[dict]:
    parsed = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for message in value.get("messages", []):
                parsed.append(
                    {
                        "phone": message.get("from", ""),
                        "body": message.get("text", {}).get("body", ""),
                        "provider_message_id": message.get("id"),
                    }
                )
    return [item for item in parsed if item["phone"] and item["body"]]
