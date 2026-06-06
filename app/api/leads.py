import csv
import io

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.enums import LeadSource, LeadStatus
from app.jobs.queue import enqueue_or_run
from app.jobs.tasks import process_new_lead
from app.models.agent import Agent
from app.models.lead import Lead
from app.schemas.agent import AssignLeadRequest
from app.schemas.common import MessageResponse
from app.schemas.lead import LeadCreate, LeadList, LeadRead, LeadUpdate
from app.services.assignment import assign_lead

router = APIRouter(prefix="/leads", tags=["leads"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=LeadRead)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)) -> Lead:
    lead = Lead(**payload.model_dump(mode="json"))
    db.add(lead)
    db.commit()
    db.refresh(lead)
    enqueue_or_run(process_new_lead, lead.id)
    db.refresh(lead)
    return lead


@router.get("", response_model=LeadList)
def list_leads(
    source: LeadSource | None = None,
    status: LeadStatus | None = None,
    agent_id: str | None = None,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> LeadList:
    query = select(Lead)
    count_query = select(func.count(Lead.id))
    clauses = []
    if source:
        clauses.append(Lead.source == source)
    if status:
        clauses.append(Lead.status == status)
    if agent_id:
        clauses.append(Lead.assigned_agent_id == agent_id)
    if search:
        like = f"%{search}%"
        clauses.append(or_(Lead.name.ilike(like), Lead.phone.ilike(like), Lead.email.ilike(like)))
    if date_from:
        clauses.append(Lead.created_at >= date_from)
    if date_to:
        clauses.append(Lead.created_at <= date_to)
    for clause in clauses:
        query = query.where(clause)
        count_query = count_query.where(clause)
    total = db.scalar(count_query) or 0
    items = db.scalars(query.order_by(Lead.created_at.desc()).limit(limit).offset(offset)).all()
    return LeadList(items=items, total=total, limit=limit, offset=offset)


@router.get("/{lead_id}", response_model=LeadRead)
def get_lead(lead_id: str, db: Session = Depends(get_db)) -> Lead:
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    return lead


@router.patch("/{lead_id}", response_model=LeadRead)
def update_lead(lead_id: str, payload: LeadUpdate, db: Session = Depends(get_db)) -> Lead:
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    for key, value in payload.model_dump(exclude_unset=True, mode="json").items():
        setattr(lead, key, value)
    db.commit()
    db.refresh(lead)
    return lead


@router.delete("/{lead_id}", response_model=MessageResponse)
def delete_lead(lead_id: str, db: Session = Depends(get_db)) -> MessageResponse:
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(404, "Lead not found")
    db.delete(lead)
    db.commit()
    return MessageResponse(message="Lead deleted")


@router.post("/{lead_id}/assign", response_model=LeadRead)
def manually_assign_lead(
    lead_id: str,
    payload: AssignLeadRequest,
    db: Session = Depends(get_db),
) -> Lead:
    lead = db.get(Lead, lead_id)
    agent = db.get(Agent, str(payload.agent_id))
    if not lead or not agent:
        raise HTTPException(404, "Lead or agent not found")
    assign_lead(db, lead, agent, reason=payload.reason)
    db.commit()
    db.refresh(lead)
    return lead


@router.post("/import-csv")
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    raw = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw))
    created = 0
    lead_ids = []
    for row in reader:
        lead = Lead(
            name=row["name"],
            phone=row["phone"],
            email=row.get("email") or None,
            source=LeadSource(row.get("source") or LeadSource.CSV),
            budget=row.get("budget") or None,
            preferred_location=row.get("preferred_location") or None,
            purchase_timeline=row.get("purchase_timeline") or None,
        )
        db.add(lead)
        db.flush()
        lead_ids.append(lead.id)
        created += 1
    db.commit()
    for lead_id in lead_ids:
        enqueue_or_run(process_new_lead, lead_id)
    return {"created": created}
