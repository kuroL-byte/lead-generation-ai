from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.jobs.queue import enqueue_or_run
from app.jobs.tasks import process_incoming_whatsapp
from app.services.whatsapp import parse_webhook_messages, store_inbound

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.get("/whatsapp")
def verify_whatsapp(
    hub_mode: str = Query(alias="hub.mode"),
    hub_challenge: str = Query(alias="hub.challenge"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
):
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return int(hub_challenge) if hub_challenge.isdigit() else hub_challenge
    raise HTTPException(403, "Invalid verification token")


@router.post("/whatsapp")
async def receive_whatsapp(request: Request, db: Session = Depends(get_db)) -> dict:
    payload = await request.json()
    stored = 0
    for item in parse_webhook_messages(payload):
        msg = store_inbound(db, **item)
        db.flush()
        enqueue_or_run(process_incoming_whatsapp, msg.id)
        stored += 1
    db.commit()
    return {"stored": stored}

