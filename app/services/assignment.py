from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agent import Agent, LeadAssignment
from app.models.lead import Lead


def assign_round_robin(db: Session, lead: Lead) -> Agent | None:
    agent = db.scalars(
        select(Agent)
        .where(Agent.active.is_(True))
        .order_by(Agent.current_lead_count.asc(), Agent.created_at.asc())
        .limit(1)
    ).first()
    if not agent:
        return None
    return assign_lead(db, lead, agent, reason="round_robin")


def assign_lead(
    db: Session,
    lead: Lead,
    agent: Agent,
    *,
    reason: str = "manual_override",
    assigned_by_user_id: str | None = None,
) -> Agent:
    if not agent.active:
        raise HTTPException(400, "Cannot assign lead to inactive agent")
    previous_agent_id = lead.assigned_agent_id
    if previous_agent_id and previous_agent_id != agent.id:
        previous = db.get(Agent, previous_agent_id)
        if previous and previous.current_lead_count > 0:
            previous.current_lead_count -= 1
    if previous_agent_id != agent.id:
        agent.current_lead_count += 1
    lead.assigned_agent_id = agent.id
    db.add(LeadAssignment(
        lead_id=lead.id,
        agent_id=agent.id,
        assigned_by_user_id=assigned_by_user_id,
        reason=reason,
    ))
    return agent

