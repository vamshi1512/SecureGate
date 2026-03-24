from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import FindingCategory, FindingSeverity, FindingStatus
from app.schemas.auth import UserRead


class FindingRead(BaseModel):
    id: str
    project_id: str
    scan_run_id: str
    project_name: str
    fingerprint: str
    title: str
    description: str
    severity: FindingSeverity
    category: FindingCategory
    scanner: str
    rule_id: str | None
    status: FindingStatus
    file_path: str | None
    line_start: int | None
    line_end: int | None
    package_name: str | None
    package_version: str | None
    fix_version: str | None
    cve: str | None
    cvss_score: float | None
    epss_score: float | None
    is_reachable: bool
    remediation: str
    remediation_notes: str
    accepted_reason: str | None
    evidence: str | None
    first_seen_at: datetime
    last_seen_at: datetime
    owner: UserRead | None = None


class FindingUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    status: FindingStatus | None = None
    owner_id: str | None = None
    remediation_notes: str | None = Field(default=None, max_length=4000)
    accepted_reason: str | None = Field(default=None, max_length=2000)

    @field_validator("owner_id", "accepted_reason", mode="before")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @model_validator(mode="after")
    def validate_accepted_risk(self) -> "FindingUpdate":
        if self.status == FindingStatus.ACCEPTED_RISK and not self.accepted_reason:
            raise ValueError("Accepted risk requires a reason")
        return self
