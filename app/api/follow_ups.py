from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.enums import FollowUpStatus
from app.models.follow_up import FollowUp
from app.models.lead import Lead
from app.models.base import utcnow
from app.schemas.follow_up import FollowUpCreate, FollowUpRead, FollowUpUpdate
from app.services.whatsapp import get_whatsapp_provider, store_outbound

router = APIRouter(prefix="/follow-ups", tags=["follow-ups"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[FollowUpRead])
def list_follow_ups(db: Session = Depends(get_db)) -> list[FollowUp]:
    return list(db.scalars(select(FollowUp).order_by(FollowUp.scheduled_time.asc())).all())


@router.post("", response_model=FollowUpRead)
def create_follow_up(payload: FollowUpCreate, db: Session = Depends(get_db)) -> FollowUp:
    follow_up = FollowUp(**payload.model_dump(mode="json"))
    db.add(follow_up)
    db.commit()
    db.refresh(follow_up)
    return follow_up


@router.patch("/{follow_up_id}", response_model=FollowUpRead)
def update_follow_up(
    follow_up_id: str, payload: FollowUpUpdate, db: Session = Depends(get_db)
) -> FollowUp:
    follow_up = db.get(FollowUp, follow_up_id)
    if not follow_up:
        raise HTTPException(404, "Follow-up not found")
    for key, value in payload.model_dump(exclude_unset=True, mode="json").items():
        setattr(follow_up, key, value)
    db.commit()
    db.refresh(follow_up)
    return follow_up


@router.post("/{follow_up_id}/send-now", response_model=FollowUpRead)
def send_follow_up_now(follow_up_id: str, db: Session = Depends(get_db)) -> FollowUp:
    follow_up = db.get(FollowUp, follow_up_id)
    if not follow_up:
        raise HTTPException(404, "Follow-up not found")
    lead = db.get(Lead, follow_up.lead_id)
    if not lead:
        follow_up.status = FollowUpStatus.FAILED
    else:
        provider_id = get_whatsapp_provider().send_text(lead.phone, follow_up.message)
        store_outbound(
            db, phone=lead.phone, body=follow_up.message, lead_id=lead.id, provider_id=provider_id
        )
        follow_up.status = FollowUpStatus.SENT
        follow_up.sent_at = utcnow()
    db.commit()
    db.refresh(follow_up)
    return follow_up

