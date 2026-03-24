from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin, utcnow
from app.models.enums import PolicyResult, ScanStatus, ScanTrigger


class ScanRun(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "scan_runs"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), index=True)
    triggered_by_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[ScanStatus] = mapped_column(Enum(ScanStatus), default=ScanStatus.QUEUED, index=True)
    trigger: Mapped[ScanTrigger] = mapped_column(Enum(ScanTrigger), default=ScanTrigger.MANUAL)
    git_ref: Mapped[str] = mapped_column(String(120), default="main")
    commit_sha: Mapped[str | None] = mapped_column(String(40), nullable=True)
    image_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    scanner_profile: Mapped[str] = mapped_column(String(80), default="full")
    queued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    summary: Mapped[dict] = mapped_column(JSON, default=dict)
    stage_summaries: Mapped[list] = mapped_column(JSON, default=list)
    policy_result: Mapped[PolicyResult | None] = mapped_column(Enum(PolicyResult), nullable=True)
    policy_details: Mapped[dict] = mapped_column(JSON, default=dict)
    blocking_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    project = relationship("Project", back_populates="scan_runs")
    triggered_by = relationship("User", back_populates="scan_runs")
    findings = relationship("Finding", back_populates="scan_run", cascade="all, delete-orphan")
