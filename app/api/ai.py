from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.jobs.tasks import qualify_lead
from app.models.lead import Lead
from app.schemas.ai import QualificationResult, QualifyLeadRequest

router = APIRouter(prefix="/ai", tags=["ai"], dependencies=[Depends(get_current_user)])


@router.post("/qualify-lead", response_model=QualificationResult)
def qualify(payload: QualifyLeadRequest, db: Session = Depends(get_db)) -> dict:
    lead = db.get(Lead, str(payload.lead_id))
    if not lead:
        raise HTTPException(404, "Lead not found")
    result = qualify_lead(
        str(payload.lead_id),
        [m.model_dump() for m in payload.conversation_messages],
        payload.project_details,
    )
    if result is None:
        raise HTTPException(404, "Lead not found")
    return result

