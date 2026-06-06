"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-06
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

user_role = sa.Enum("ADMIN", "AGENT", "MARKETING_MANAGER", name="userrole")
lead_source = sa.Enum(
    "FACEBOOK", "INSTAGRAM", "GOOGLE", "WEBSITE", "HOUSING", "MAGICBRICKS", "ACRES99", "CSV", "MANUAL",
    name="leadsource",
)
lead_status = sa.Enum(
    "NEW", "CONTACTED", "QUALIFIED", "HOT", "WARM", "COLD", "SITE_VISIT_SCHEDULED",
    "SITE_VISIT_COMPLETED", "LOST", "CONVERTED", name="leadstatus",
)
ai_category = sa.Enum("HOT", "WARM", "COLD", name="aicategory")
message_channel = sa.Enum("WHATSAPP", name="messagechannel")
message_direction = sa.Enum("INBOUND", "OUTBOUND", name="messagedirection")
site_visit_status = sa.Enum("SCHEDULED", "CONFIRMED", "COMPLETED", "CANCELLED", "NO_SHOW", name="sitevisitstatus")
follow_up_status = sa.Enum("PENDING", "SENT", "FAILED", "CANCELLED", name="followupstatus")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_created_at"), "users", ["created_at"])
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "projects",
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("price_range", sa.String(255), nullable=True),
        sa.Column("brochure_url", sa.String(500), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_projects_active"), "projects", ["active"])
    op.create_index(op.f("ix_projects_created_at"), "projects", ["created_at"])
    op.create_index(op.f("ix_projects_name"), "projects", ["name"])

    op.create_table(
        "agents",
        sa.Column("user_id", sa.String(36), nullable=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("phone", sa.String(32), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("current_lead_count", sa.Integer(), nullable=False),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_agents_active"), "agents", ["active"])
    op.create_index(op.f("ix_agents_created_at"), "agents", ["created_at"])
    op.create_index(op.f("ix_agents_user_id"), "agents", ["user_id"])

    op.create_table(
        "leads",
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("phone", sa.String(32), nullable=False),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("source", lead_source, nullable=False),
        sa.Column("project_id", sa.String(36), nullable=True),
        sa.Column("budget", sa.String(255), nullable=True),
        sa.Column("preferred_location", sa.String(255), nullable=True),
        sa.Column("purchase_timeline", sa.String(255), nullable=True),
        sa.Column("status", lead_status, nullable=False),
        sa.Column("ai_score", sa.Float(), nullable=True),
        sa.Column("ai_category", ai_category, nullable=True),
        sa.Column("ai_summary", sa.Text(), nullable=True),
        sa.Column("qualification_reason", sa.Text(), nullable=True),
        sa.Column("assigned_agent_id", sa.String(36), nullable=True),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["assigned_agent_id"], ["agents.id"]),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_leads_assigned_agent_id"), "leads", ["assigned_agent_id"])
    op.create_index("ix_leads_agent_created", "leads", ["assigned_agent_id", "created_at"])
    op.create_index(op.f("ix_leads_created_at"), "leads", ["created_at"])
    op.create_index(op.f("ix_leads_email"), "leads", ["email"])
    op.create_index(op.f("ix_leads_phone"), "leads", ["phone"])
    op.create_index(op.f("ix_leads_project_id"), "leads", ["project_id"])
    op.create_index(op.f("ix_leads_source"), "leads", ["source"])
    op.create_index("ix_leads_source_status", "leads", ["source", "status"])
    op.create_index(op.f("ix_leads_status"), "leads", ["status"])

    op.create_table(
        "lead_assignments",
        sa.Column("lead_id", sa.String(36), nullable=False),
        sa.Column("agent_id", sa.String(36), nullable=False),
        sa.Column("assigned_by_user_id", sa.String(36), nullable=True),
        sa.Column("reason", sa.String(255), nullable=False),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["agent_id"], ["agents.id"]),
        sa.ForeignKeyConstraint(["assigned_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lead_assignments_agent_id"), "lead_assignments", ["agent_id"])
    op.create_index(op.f("ix_lead_assignments_created_at"), "lead_assignments", ["created_at"])
    op.create_index(op.f("ix_lead_assignments_lead_id"), "lead_assignments", ["lead_id"])

    op.create_table(
        "messages",
        sa.Column("lead_id", sa.String(36), nullable=True),
        sa.Column("phone", sa.String(32), nullable=False),
        sa.Column("channel", message_channel, nullable=False),
        sa.Column("direction", message_direction, nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("provider_message_id", sa.String(255), nullable=True),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_messages_created_at"), "messages", ["created_at"])
    op.create_index(op.f("ix_messages_lead_id"), "messages", ["lead_id"])
    op.create_index(op.f("ix_messages_phone"), "messages", ["phone"])

    op.create_table(
        "site_visits",
        sa.Column("lead_id", sa.String(36), nullable=False),
        sa.Column("agent_id", sa.String(36), nullable=True),
        sa.Column("project_id", sa.String(36), nullable=True),
        sa.Column("visit_datetime", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", site_visit_status, nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("google_calendar_event_id", sa.String(255), nullable=True),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["agent_id"], ["agents.id"]),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_site_visits_agent_id"), "site_visits", ["agent_id"])
    op.create_index(op.f("ix_site_visits_created_at"), "site_visits", ["created_at"])
    op.create_index(op.f("ix_site_visits_lead_id"), "site_visits", ["lead_id"])
    op.create_index(op.f("ix_site_visits_project_id"), "site_visits", ["project_id"])
    op.create_index(op.f("ix_site_visits_status"), "site_visits", ["status"])
    op.create_index(op.f("ix_site_visits_visit_datetime"), "site_visits", ["visit_datetime"])

    op.create_table(
        "follow_ups",
        sa.Column("lead_id", sa.String(36), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("scheduled_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", follow_up_status, nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_follow_ups_created_at"), "follow_ups", ["created_at"])
    op.create_index(op.f("ix_follow_ups_lead_id"), "follow_ups", ["lead_id"])
    op.create_index(op.f("ix_follow_ups_scheduled_time"), "follow_ups", ["scheduled_time"])
    op.create_index(op.f("ix_follow_ups_status"), "follow_ups", ["status"])

    op.create_table(
        "audit_logs",
        sa.Column("actor_user_id", sa.String(36), nullable=True),
        sa.Column("entity_type", sa.String(80), nullable=False),
        sa.Column("entity_id", sa.String(36), nullable=True),
        sa.Column("action", sa.String(120), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_audit_logs_created_at"), "audit_logs", ["created_at"])
    op.create_index(op.f("ix_audit_logs_entity_id"), "audit_logs", ["entity_id"])
    op.create_index(op.f("ix_audit_logs_entity_type"), "audit_logs", ["entity_type"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("follow_ups")
    op.drop_table("site_visits")
    op.drop_table("messages")
    op.drop_table("lead_assignments")
    op.drop_table("leads")
    op.drop_table("agents")
    op.drop_table("projects")
    op.drop_table("users")
    for enum in [
        follow_up_status, site_visit_status, message_direction, message_channel,
        ai_category, lead_status, lead_source, user_role,
    ]:
        enum.drop(op.get_bind(), checkfirst=True)

