from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.project import Project


class ProjectRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[Project]:
        result = await self.session.execute(
            select(Project)
            .options(selectinload(Project.policy), selectinload(Project.scan_runs))
            .order_by(Project.name)
        )
        return list(result.scalars().unique().all())

    async def get_by_id(self, project_id: str) -> Project | None:
        result = await self.session.execute(
            select(Project)
            .options(selectinload(Project.policy), selectinload(Project.scan_runs))
            .where(Project.id == project_id)
        )
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Project | None:
        result = await self.session.execute(select(Project).where(Project.slug == slug))
        return result.scalar_one_or_none()

    async def add(self, project: Project) -> Project:
        self.session.add(project)
        await self.session.flush()
        return project
