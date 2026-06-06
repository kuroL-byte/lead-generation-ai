from sqlalchemy import Enum, Float, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import AICategory, LeadSource, LeadStatus
from app.models.base import Base, TimestampMixin, UUIDMixin


class Lead(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "leads"
    __table_args__ = (
        Index("ix_leads_source_status", "source", "status"),
        Index("ix_leads_agent_created", "assigned_agent_id", "created_at"),
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    source: Mapped[LeadSource] = mapped_column(Enum(LeadSource), nullable=False, index=True)
    project_id: Mapped[str | None] = mapped_column(ForeignKey("projects.id"), nullable=True, index=True)
    budget: Mapped[str | None] = mapped_column(String(255), nullable=True)
    preferred_location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    purchase_timeline: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[LeadStatus] = mapped_column(Enum(LeadStatus), default=LeadStatus.NEW, index=True)
    ai_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_category: Mapped[AICategory | None] = mapped_column(Enum(AICategory), nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    qualification_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    assigned_agent_id: Mapped[str | None] = mapped_column(
        ForeignKey("agents.id"), nullable=True, index=True
    )

    assigned_agent = relationship("Agent", back_populates="leads")
    project = relationship("Project", back_populates="leads")
    messages = relationship("Message", back_populates="lead", cascade="all, delete-orphan")

