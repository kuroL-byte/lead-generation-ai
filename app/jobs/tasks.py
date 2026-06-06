from datetime import timedelta

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.enums import FollowUpStatus, LeadStatus
from app.models.follow_up import FollowUp
from app.models.lead import Lead
from app.models.message import Message
from app.models.project import Project
from app.schemas.ai import ConversationMessage
from app.services.ai import apply_qualification, get_ai_provider
from app.services.assignment import assign_round_robin
from app.services.audit import write_audit
from app.services.whatsapp import default_welcome_message, get_whatsapp_provider, store_outbound
from app.models.base import utcnow


def process_new_lead(lead_id: str) -> None:
    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        if not lead:
            return
        if not lead.assigned_agent_id:
            assign_round_robin(db, lead)
        db.commit()
    send_welcome_whatsapp(lead_id)
    schedule_followups(lead_id)
    qualify_lead(lead_id)


def qualify_lead(
    lead_id: str, messages: list[dict] | None = None, project_details: dict | None = None
) -> dict | None:
    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        if not lead:
            return None
        conversation = [
            ConversationMessage.model_validate(message) for message in (messages or _lead_messages(db, lead))
        ]
        result = get_ai_provider().qualify(
            lead=lead,
            messages=conversation,
            project_details=project_details or _project_details(db, lead),
        )
        apply_qualification(lead, result)
        write_audit(
            db,
            action="lead_qualified",
            entity_type="lead",
            entity_id=lead.id,
            metadata=result.model_dump(mode="json"),
        )
        db.commit()
        if lead.status == LeadStatus.HOT:
            notify_agent_hot_lead(lead.id)
        return result.model_dump(mode="json")


def send_welcome_whatsapp(lead_id: str) -> None:
    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        if not lead:
            return
        project = db.get(Project, lead.project_id) if lead.project_id else None
        body = default_welcome_message(lead.name, project.name if project else "our project")
        provider_id = get_whatsapp_provider().send_text(lead.phone, body)
        store_outbound(db, phone=lead.phone, body=body, lead_id=lead.id, provider_id=provider_id)
        lead.status = LeadStatus.CONTACTED
        db.commit()


def schedule_followups(lead_id: str) -> None:
    schedule = [
        (1, "Just checking in. Would you like help shortlisting the best unit options?"),
        (3, "Here is the project brochure. I can also share pricing details for your budget."),
        (7, "Quick price update: selected units may have revised offers this week."),
        (15, "Inventory update: a few suitable options are available. Should I reserve a visit slot?"),
        (30, "Still exploring? I can help compare options and current availability."),
    ]
    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        if not lead:
            return
        existing = db.scalar(select(FollowUp).where(FollowUp.lead_id == lead_id))
        if existing:
            return
        now = utcnow()
        for days, message in schedule:
            db.add(FollowUp(lead_id=lead_id, message=message, scheduled_time=now + timedelta(days=days)))
        db.commit()


def process_incoming_whatsapp(message_id: str) -> None:
    with SessionLocal() as db:
        message = db.get(Message, message_id)
        if not message or not message.lead_id:
            return
        lead = db.get(Lead, message.lead_id)
        result = get_ai_provider().qualify(
            lead=lead,
            messages=[ConversationMessage(role="user", content=message.body)],
            project_details=_project_details(db, lead),
        )
        apply_qualification(lead, result)
        reply = result.recommended_next_action
        provider_id = get_whatsapp_provider().send_text(lead.phone, reply)
        store_outbound(db, phone=lead.phone, body=reply, lead_id=lead.id, provider_id=provider_id)
        write_audit(
            db,
            action="incoming_whatsapp_processed",
            entity_type="lead",
            entity_id=lead.id,
            metadata=result.model_dump(mode="json"),
        )
        db.commit()
        if lead.status == LeadStatus.HOT:
            notify_agent_hot_lead(lead.id)


def send_due_followups() -> int:
    with SessionLocal() as db:
        due = db.scalars(
            select(FollowUp).where(
                FollowUp.status == FollowUpStatus.PENDING,
                FollowUp.scheduled_time <= utcnow(),
            )
        ).all()
        sent = 0
        for follow_up in due:
            lead = db.get(Lead, follow_up.lead_id)
            if not lead:
                follow_up.status = FollowUpStatus.FAILED
                continue
            provider_id = get_whatsapp_provider().send_text(lead.phone, follow_up.message)
            store_outbound(
                db,
                phone=lead.phone,
                body=follow_up.message,
                lead_id=lead.id,
                provider_id=provider_id,
            )
            follow_up.status = FollowUpStatus.SENT
            follow_up.sent_at = utcnow()
            sent += 1
        db.commit()
        return sent


def notify_agent_hot_lead(lead_id: str) -> None:
    with SessionLocal() as db:
        lead = db.get(Lead, lead_id)
        if not lead or not lead.assigned_agent_id:
            return
        write_audit(
            db,
            action="agent_hot_lead_notified",
            entity_type="lead",
            entity_id=lead.id,
            metadata={"agent_id": lead.assigned_agent_id},
        )
        db.commit()


def _lead_messages(db, lead: Lead) -> list[dict]:
    rows = db.scalars(select(Message).where(Message.lead_id == lead.id).order_by(Message.created_at)).all()
    return [
        {"role": "user" if row.direction == "INBOUND" else "assistant", "content": row.body}
        for row in rows
    ]


def _project_details(db, lead: Lead) -> dict:
    project = db.get(Project, lead.project_id) if lead.project_id else None
    if not project:
        return {}
    return {
        "name": project.name,
        "location": project.location,
        "price_range": project.price_range,
        "description": project.description,
    }

