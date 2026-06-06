from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import SiteVisitStatus
from app.models.base import Base, TimestampMixin, UUIDMixin


class SiteVisit(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "site_visits"

    lead_id: Mapped[str] = mapped_column(ForeignKey("leads.id"), nullable=False, index=True)
    agent_id: Mapped[str | None] = mapped_column(ForeignKey("agents.id"), nullable=True, index=True)
    project_id: Mapped[str | None] = mapped_column(ForeignKey("projects.id"), nullable=True, index=True)
    visit_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    status: Mapped[SiteVisitStatus] = mapped_column(
        Enum(SiteVisitStatus), default=SiteVisitStatus.SCHEDULED, index=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    google_calendar_event_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

