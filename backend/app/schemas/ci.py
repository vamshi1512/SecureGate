from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import PolicyResult
from app.schemas.summary import ScanSummaryRead

class PipelineSimulationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    project_id: str
    branch: str = Field(default="refs/heads/main", min_length=1, max_length=120)
    commit_sha: str | None = Field(default=None, max_length=64)


class PipelineStageRead(BaseModel):
    name: str
    status: str
    detail: str
    finding_count: int


class PipelineSimulationRead(BaseModel):
    project_name: str
    scan_id: str
    blocked: bool
    policy_result: PolicyResult | str
    summary: ScanSummaryRead
    blocking_reason: str | None
    stages: list[PipelineStageRead]
