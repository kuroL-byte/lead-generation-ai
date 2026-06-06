from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.enums import LeadStatus, SiteVisitStatus
from app.models.lead import Lead
from app.models.site_visit import SiteVisit
from app.schemas.site_visit import SiteVisitCreate, SiteVisitRead, SiteVisitUpdate
from app.services.calendar import get_calendar_provider

router = APIRouter(prefix="/site-visits", tags=["site-visits"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=SiteVisitRead)
def create_site_visit(payload: SiteVisitCreate, db: Session = Depends(get_db)) -> SiteVisit:
    lead = db.get(Lead, str(payload.lead_id))
    if not lead:
        raise HTTPException(404, "Lead not found")
    agent_id = str(payload.agent_id) if payload.agent_id else lead.assigned_agent_id
    event_id = get_calendar_provider().create_site_visit_event(
        title=f"Site visit: {lead.name}", start_time=payload.visit_datetime, notes=payload.notes
    )
    visit = SiteVisit(
        lead_id=lead.id,
        agent_id=agent_id,
        project_id=str(payload.project_id) if payload.project_id else lead.project_id,
        visit_datetime=payload.visit_datetime,
        notes=payload.notes,
        google_calendar_event_id=event_id,
    )
    lead.status = LeadStatus.SITE_VISIT_SCHEDULED
    db.add(visit)
    db.commit()
    db.refresh(visit)
    return visit


@router.get("", response_model=list[SiteVisitRead])
def list_site_visits(db: Session = Depends(get_db)) -> list[SiteVisit]:
    return list(db.scalars(select(SiteVisit).order_by(SiteVisit.visit_datetime.desc())).all())


@router.patch("/{visit_id}", response_model=SiteVisitRead)
def update_site_visit(
    visit_id: str, payload: SiteVisitUpdate, db: Session = Depends(get_db)
) -> SiteVisit:
    visit = db.get(SiteVisit, visit_id)
    if not visit:
        raise HTTPException(404, "Site visit not found")
    for key, value in payload.model_dump(exclude_unset=True, mode="json").items():
        setattr(visit, key, value)
    db.commit()
    db.refresh(visit)
    return visit


@router.post("/{visit_id}/complete", response_model=SiteVisitRead)
def complete_site_visit(visit_id: str, db: Session = Depends(get_db)) -> SiteVisit:
    visit = db.get(SiteVisit, visit_id)
    if not visit:
        raise HTTPException(404, "Site visit not found")
    visit.status = SiteVisitStatus.COMPLETED
    lead = db.get(Lead, visit.lead_id)
    if lead:
        lead.status = LeadStatus.SITE_VISIT_COMPLETED
    db.commit()
    db.refresh(visit)
    return visit


@router.post("/{visit_id}/cancel", response_model=SiteVisitRead)
def cancel_site_visit(visit_id: str, db: Session = Depends(get_db)) -> SiteVisit:
    visit = db.get(SiteVisit, visit_id)
    if not visit:
        raise HTTPException(404, "Site visit not found")
    visit.status = SiteVisitStatus.CANCELLED
    db.commit()
    db.refresh(visit)
    return visit

