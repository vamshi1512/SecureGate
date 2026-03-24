from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.finding import Finding
from app.models.scan import ScanRun


class FindingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, finding_id: str) -> Finding | None:
        result = await self.session.execute(
            select(Finding)
            .options(selectinload(Finding.project), selectinload(Finding.owner), selectinload(Finding.scan_run))
            .where(Finding.id == finding_id)
        )
        return result.scalar_one_or_none()

    async def add_all(self, findings: list[Finding]) -> None:
        self.session.add_all(findings)
        await self.session.flush()

    async def list_latest(self, limit: int = 250) -> list[Finding]:
        result = await self.session.execute(
            select(Finding)
            .options(selectinload(Finding.project), selectinload(Finding.owner), selectinload(Finding.scan_run))
            .join(ScanRun, Finding.scan_run_id == ScanRun.id)
            .order_by(desc(ScanRun.queued_at), desc(Finding.created_at))
            .limit(limit)
        )
        return list(result.scalars().unique().all())

    async def list_previous_for_project(self, project_id: str, before_scan_id: str | None = None) -> list[Finding]:
        stmt = (
            select(Finding)
            .options(selectinload(Finding.owner))
            .join(ScanRun, Finding.scan_run_id == ScanRun.id)
            .where(Finding.project_id == project_id)
            .order_by(desc(ScanRun.queued_at))
        )
        if before_scan_id:
            current = await self.session.get(ScanRun, before_scan_id)
            if current and current.queued_at:
                stmt = stmt.where(ScanRun.queued_at < current.queued_at)
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())
