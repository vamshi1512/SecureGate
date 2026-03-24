from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.finding import Finding
from app.models.scan import ScanRun


class ScanRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_recent(self, limit: int = 50) -> list[ScanRun]:
        result = await self.session.execute(
            select(ScanRun)
            .options(selectinload(ScanRun.project), selectinload(ScanRun.triggered_by))
            .order_by(desc(ScanRun.queued_at))
            .limit(limit)
        )
        return list(result.scalars().unique().all())

    async def list_for_project(self, project_id: str, limit: int = 20) -> list[ScanRun]:
        result = await self.session.execute(
            select(ScanRun)
            .options(selectinload(ScanRun.project), selectinload(ScanRun.triggered_by))
            .where(ScanRun.project_id == project_id)
            .order_by(desc(ScanRun.queued_at))
            .limit(limit)
        )
        return list(result.scalars().unique().all())

    async def get_by_id(self, scan_id: str) -> ScanRun | None:
        result = await self.session.execute(
            select(ScanRun)
            .options(
                selectinload(ScanRun.project),
                selectinload(ScanRun.findings).selectinload(Finding.owner),
                selectinload(ScanRun.triggered_by),
            )
            .where(ScanRun.id == scan_id)
        )
        return result.scalar_one_or_none()

    async def add(self, scan_run: ScanRun) -> ScanRun:
        self.session.add(scan_run)
        await self.session.flush()
        return scan_run
