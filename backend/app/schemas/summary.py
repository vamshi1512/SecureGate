from __future__ import annotations

from pydantic import BaseModel


class SeveritySummaryRead(BaseModel):
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    info: int = 0


class CategorySummaryRead(BaseModel):
    code: int = 0
    dependency: int = 0
    container: int = 0
    secret: int = 0


class StatusSummaryRead(BaseModel):
    open: int = 0
    in_review: int = 0
    resolved: int = 0
    accepted_risk: int = 0


class ScanSummaryRead(BaseModel):
    total_findings: int = 0
    severity: SeveritySummaryRead = SeveritySummaryRead()
    category: CategorySummaryRead = CategorySummaryRead()
    status: StatusSummaryRead = StatusSummaryRead()
    risk_score: int = 0
