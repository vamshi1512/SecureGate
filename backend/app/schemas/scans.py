from __future__ import annotations

from datetime import datetime

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import FindingCategory, FindingSeverity, PolicyResult, ScanStatus, ScanTrigger
from app.schemas.summary import ScanSummaryRead


class ScanCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    project_id: str
    trigger: ScanTrigger = ScanTrigger.MANUAL
    git_ref: str = Field(default="main", min_length=1, max_length=120)
    commit_sha: str | None = Field(default=None, max_length=64)
    scanner_profile: Literal["full", "quick", "delta"] = "full"


class StageSummaryRead(BaseModel):
    key: str
    label: str
    finding_count: int
    detail: str
    status: Literal["queued", "running", "completed", "passed", "blocked", "failed"]


class ScanRead(BaseModel):
    id: str
    project_id: str
    project_name: str
    status: ScanStatus
    trigger: ScanTrigger
    git_ref: str
    commit_sha: str | None
    scanner_profile: str
    queued_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    duration_seconds: int | None
    policy_result: PolicyResult | None
    blocking_reason: str | None
    summary: ScanSummaryRead
    stage_summaries: list[StageSummaryRead]


class ScanComparisonItem(BaseModel):
    fingerprint: str
    title: str
    severity: FindingSeverity
    category: FindingCategory
    project_name: str


class ScanComparisonRead(BaseModel):
    scan_id: str
    baseline_id: str | None
    new_count: int
    resolved_count: int
    persistent_count: int
    new_findings: list[ScanComparisonItem]
    resolved_findings: list[ScanComparisonItem]
