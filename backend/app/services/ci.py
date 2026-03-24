from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import PolicyResult, ScanTrigger
from app.models.user import User
from app.schemas.ci import PipelineSimulationRead, PipelineSimulationRequest, PipelineStageRead
from app.schemas.scans import ScanCreate
from app.services.scans import ScansService


class CIService:
    def __init__(self, session: AsyncSession) -> None:
        self.scans = ScansService(session)

    async def simulate(self, payload: PipelineSimulationRequest, actor: User | None) -> PipelineSimulationRead:
        scan = await self.scans.create_scan(
            ScanCreate(
                project_id=payload.project_id,
                trigger=ScanTrigger.CI,
                git_ref=payload.branch,
                commit_sha=payload.commit_sha,
            ),
            actor=actor,
            execute_inline=True,
            auto_commit=False,
        )
        stages = [
            PipelineStageRead(
                name=stage["label"],
                status=stage["status"],
                detail=stage["detail"],
                finding_count=stage["finding_count"],
            )
            for stage in scan.stage_summaries
        ]
        stages.append(
            PipelineStageRead(
                name="Policy Gate",
                status="blocked" if scan.policy_result == PolicyResult.FAIL else "passed",
                detail=scan.blocking_reason or "Policy checks passed",
                finding_count=scan.summary.get("total_findings", 0),
            )
        )
        return PipelineSimulationRead(
            project_name=scan.project.name if scan.project else "",
            scan_id=scan.id,
            blocked=scan.policy_result == PolicyResult.FAIL,
            policy_result=scan.policy_result.value if scan.policy_result else "pending",
            summary=scan.summary or {},
            blocking_reason=scan.blocking_reason,
            stages=stages,
        )
