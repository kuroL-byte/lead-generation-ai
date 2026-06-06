from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.schemas.message import MessageRead, WhatsAppSendRequest
from app.services.whatsapp import get_whatsapp_provider, store_outbound

router = APIRouter(prefix="/messages", tags=["messages"], dependencies=[Depends(get_current_user)])


@router.post("/send-whatsapp", response_model=MessageRead)
def send_whatsapp(payload: WhatsAppSendRequest, db: Session = Depends(get_db)):
    provider_id = get_whatsapp_provider().send_text(payload.phone, payload.message)
    msg = store_outbound(
        db,
        phone=payload.phone,
        body=payload.message,
        lead_id=str(payload.lead_id) if payload.lead_id else None,
        provider_id=provider_id,
    )
    db.commit()
    db.refresh(msg)
    return msg

