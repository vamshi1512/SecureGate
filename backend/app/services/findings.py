from __future__ import annotations

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.errors import ApiError
from app.models.enums import FindingCategory, FindingSeverity, FindingStatus
from app.models.finding import Finding
from app.models.scan import ScanRun
from app.models.user import User
from app.repositories.findings import FindingRepository
from app.repositories.users import UserRepository
from app.schemas.findings import FindingUpdate
from app.services.audit import AuditService
from app.services.presentation import severity_key


class FindingsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = FindingRepository(session)
        self.users = UserRepository(session)
        self.audit = AuditService(session)

    async def list_findings(
        self,
        *,
        severity: FindingSeverity | None = None,
        category: FindingCategory | None = None,
        status: FindingStatus | None = None,
        project_id: str | None = None,
        search: str | None = None,
        limit: int = 250,
    ) -> list[Finding]:
        latest_scan_subquery = (
            select(ScanRun.project_id, func.max(ScanRun.queued_at).label("latest_queued_at"))
            .group_by(ScanRun.project_id)
            .subquery()
        )
        stmt = (
            select(Finding)
            .options(selectinload(Finding.project), selectinload(Finding.owner), selectinload(Finding.scan_run))
            .join(ScanRun, Finding.scan_run_id == ScanRun.id)
            .join(
                latest_scan_subquery,
                and_(
                    ScanRun.project_id == latest_scan_subquery.c.project_id,
                    ScanRun.queued_at == latest_scan_subquery.c.latest_queued_at,
                ),
            )
        )

        if severity:
            stmt = stmt.where(Finding.severity == severity)
        if category:
            stmt = stmt.where(Finding.category == category)
        if status:
            stmt = stmt.where(Finding.status == status)
        if project_id:
            stmt = stmt.where(Finding.project_id == project_id)
        if search:
            pattern = f"%{search.lower()}%"
            stmt = stmt.where(
                func.lower(Finding.title).like(pattern)
                | func.lower(func.coalesce(Finding.file_path, "")).like(pattern)
                | func.lower(func.coalesce(Finding.package_name, "")).like(pattern)
            )
        stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        findings = list(result.scalars().unique().all())
        findings.sort(key=lambda item: (severity_key(item), -(item.cvss_score or 0), item.title))
        return findings

    async def update_finding(self, finding_id: str, payload: FindingUpdate, actor: User | None) -> Finding:
        finding = await self.repository.get_by_id(finding_id)
        if not finding:
            raise ApiError("finding_not_found", "Finding not found", status_code=404)

        if payload.owner_id is not None:
            if payload.owner_id == "":
                finding.owner_id = None
            else:
                owner = await self.users.get_by_id(payload.owner_id)
                if not owner:
                    raise ApiError("owner_not_found", "Selected owner was not found", status_code=404)
                finding.owner_id = owner.id

        if payload.status is not None:
            if payload.status == FindingStatus.ACCEPTED_RISK and not payload.accepted_reason and not finding.accepted_reason:
                raise ApiError("accepted_reason_required", "Accepted risk requires a reason", status_code=400)
            finding.status = payload.status

        if payload.remediation_notes is not None:
            finding.remediation_notes = payload.remediation_notes
        if payload.accepted_reason is not None:
            finding.accepted_reason = payload.accepted_reason

        await self.audit.record(
            action="finding.updated",
            entity_type="finding",
            entity_id=finding.id,
            message=f"Updated finding {finding.title}",
            actor=actor,
            details={"status": finding.status.value},
        )
        return finding
