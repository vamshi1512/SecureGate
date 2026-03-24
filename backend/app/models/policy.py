from __future__ import annotations

from sqlalchemy import Boolean, Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import PolicyMode


class Policy(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "policies"

    name: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    mode: Mapped[PolicyMode] = mapped_column(Enum(PolicyMode), default=PolicyMode.BLOCKING)
    critical_threshold: Mapped[int] = mapped_column(Integer, default=0)
    high_threshold: Mapped[int] = mapped_column(Integer, default=2)
    medium_threshold: Mapped[int] = mapped_column(Integer, default=10)
    secret_threshold: Mapped[int] = mapped_column(Integer, default=0)
    fail_on_reachable_critical: Mapped[bool] = mapped_column(Boolean, default=True)
    fail_on_new_critical: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    projects = relationship("Project", back_populates="policy")
