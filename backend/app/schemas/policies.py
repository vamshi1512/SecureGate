from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import PolicyMode


class PolicyCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=2000)
    mode: PolicyMode = PolicyMode.BLOCKING
    critical_threshold: int = Field(default=0, ge=0)
    high_threshold: int = Field(default=2, ge=0)
    medium_threshold: int = Field(default=10, ge=0)
    secret_threshold: int = Field(default=0, ge=0)
    fail_on_reachable_critical: bool = True
    fail_on_new_critical: bool = False
    is_active: bool = True


class PolicyRead(BaseModel):
    id: str
    name: str
    description: str
    mode: PolicyMode
    critical_threshold: int
    high_threshold: int
    medium_threshold: int
    secret_threshold: int
    fail_on_reachable_critical: bool
    fail_on_new_critical: bool
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
