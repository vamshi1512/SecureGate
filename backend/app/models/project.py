from __future__ import annotations

from sqlalchemy import JSON, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ProjectEnvironment, ProjectTier


class Project(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(160), unique=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    repo_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    repository_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    default_branch: Mapped[str] = mapped_column(String(80), default="main")
    language: Mapped[str] = mapped_column(String(80), default="Python")
    package_manager: Mapped[str] = mapped_column(String(80), default="pip")
    image_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    owner_team: Mapped[str] = mapped_column(String(120), default="Platform Security")
    environment: Mapped[ProjectEnvironment] = mapped_column(Enum(ProjectEnvironment), default=ProjectEnvironment.PRODUCTION)
    tier: Mapped[ProjectTier] = mapped_column(Enum(ProjectTier), default=ProjectTier.TIER_1)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    policy_id: Mapped[str | None] = mapped_column(ForeignKey("policies.id"), nullable=True)

    policy = relationship("Policy", back_populates="projects")
    scan_runs = relationship("ScanRun", back_populates="project", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="project")
