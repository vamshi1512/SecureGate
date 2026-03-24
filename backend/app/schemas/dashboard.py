from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.models.enums import FindingCategory, FindingSeverity, PolicyResult, ProjectTier, ScanStatus, ScanTrigger
from app.schemas.summary import ScanSummaryRead


class MetricCardRead(BaseModel):
    label: str
    value: str
    delta: str
    tone: str
    hint: str


class SeverityBucketRead(BaseModel):
    severity: FindingSeverity
    count: int


class CategoryBucketRead(BaseModel):
    category: FindingCategory
    count: int


class TrendPointRead(BaseModel):
    timestamp: datetime
    critical: int
    high: int
    medium: int
    low: int


class VulnerableProjectRead(BaseModel):
    id: str
    name: str
    owner_team: str
    tier: ProjectTier
    risk_score: int
    open_findings: int
    critical_findings: int
    policy_result: PolicyResult | None
    latest_scan_at: datetime | None


class ComplianceBucketRead(BaseModel):
    label: str
    count: int


class RecentScanRead(BaseModel):
    id: str
    project_name: str
    trigger: ScanTrigger
    policy_result: PolicyResult | None
    status: ScanStatus
    queued_at: datetime
    summary: ScanSummaryRead


class DashboardOverview(BaseModel):
    metrics: list[MetricCardRead]
    severity_breakdown: list[SeverityBucketRead]
    category_breakdown: list[CategoryBucketRead]
    trend: list[TrendPointRead]
    vulnerable_projects: list[VulnerableProjectRead]
    compliance_summary: list[ComplianceBucketRead]
    recent_scans: list[RecentScanRead]
