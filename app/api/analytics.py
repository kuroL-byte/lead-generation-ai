from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.enums import AICategory, LeadStatus, SiteVisitStatus
from app.models.agent import Agent
from app.models.lead import Lead
from app.models.site_visit import SiteVisit

router = APIRouter(prefix="/analytics", tags=["analytics"], dependencies=[Depends(get_current_user)])


@router.get("/overview")
def overview(db: Session = Depends(get_db)) -> dict:
    total = db.scalar(select(func.count(Lead.id))) or 0
    hot = _lead_count(db, AICategory.HOT)
    warm = _lead_count(db, AICategory.WARM)
    cold = _lead_count(db, AICategory.COLD)
    scheduled = db.scalar(
        select(func.count(SiteVisit.id)).where(SiteVisit.status == SiteVisitStatus.SCHEDULED)
    ) or 0
    completed = db.scalar(
        select(func.count(SiteVisit.id)).where(SiteVisit.status == SiteVisitStatus.COMPLETED)
    ) or 0
    converted = db.scalar(select(func.count(Lead.id)).where(Lead.status == LeadStatus.CONVERTED)) or 0
    return {
        "total_leads": total,
        "hot_leads": hot,
        "warm_leads": warm,
        "cold_leads": cold,
        "site_visits_scheduled": scheduled,
        "site_visits_completed": completed,
        "conversion_rate": round((converted / total) * 100, 2) if total else 0,
    }


@router.get("/source-performance")
def source_performance(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(select(Lead.source, func.count(Lead.id)).group_by(Lead.source)).all()
    output = []
    for source, count in rows:
        converted = db.scalar(
            select(func.count(Lead.id)).where(Lead.source == source, Lead.status == LeadStatus.CONVERTED)
        ) or 0
        output.append(
            {
                "source": source,
                "lead_count": count,
                "converted_count": converted,
                "conversion_rate": round((converted / count) * 100, 2) if count else 0,
            }
        )
    return output


@router.get("/agent-performance")
def agent_performance(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(
        select(Agent.id, Agent.name, func.count(Lead.id))
        .join(Lead, Lead.assigned_agent_id == Agent.id, isouter=True)
        .group_by(Agent.id, Agent.name)
    ).all()
    return [{"agent_id": agent_id, "agent_name": name, "assigned_leads": count} for agent_id, name, count in rows]


@router.get("/conversion-funnel")
def conversion_funnel(db: Session = Depends(get_db)) -> dict:
    rows = db.execute(select(Lead.status, func.count(Lead.id)).group_by(Lead.status)).all()
    return {status.value: count for status, count in rows}


@router.get("/site-visits")
def site_visits(db: Session = Depends(get_db)) -> dict:
    rows = db.execute(select(SiteVisit.status, func.count(SiteVisit.id)).group_by(SiteVisit.status)).all()
    return {status.value: count for status, count in rows}


def _lead_count(db: Session, category: AICategory) -> int:
    return db.scalar(select(func.count(Lead.id)).where(Lead.ai_category == category)) or 0

