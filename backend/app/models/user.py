from __future__ import annotations

from sqlalchemy import Boolean, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import UserRole


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), index=True)
    team: Mapped[str] = mapped_column(String(120), default="Platform Security")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    assigned_findings = relationship("Finding", back_populates="owner", foreign_keys="Finding.owner_id")
    scan_runs = relationship("ScanRun", back_populates="triggered_by")
