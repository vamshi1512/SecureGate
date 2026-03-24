from __future__ import annotations

import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ApiError
from app.models.project import Project
from app.models.user import User
from app.repositories.policies import PolicyRepository
from app.repositories.projects import ProjectRepository
from app.schemas.projects import ProjectCreate
from app.services.audit import AuditService


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return cleaned or "project"


class ProjectsService:
    def __init__(self, session: AsyncSession) -> None:
        self.projects = ProjectRepository(session)
        self.policies = PolicyRepository(session)
        self.audit = AuditService(session)

    async def list_projects(self) -> list[Project]:
        return await self.projects.list_all()

    async def create_project(self, payload: ProjectCreate, actor: User | None) -> Project:
        slug = payload.slug or slugify(payload.name)
        if await self.projects.get_by_slug(slug):
            raise ApiError("project_exists", f"Project slug '{slug}' is already registered", status_code=409)

        policy_id = payload.policy_id
        if policy_id is None:
            default_policy = await self.policies.get_first_active()
            policy_id = default_policy.id if default_policy else None

        project = Project(
            name=payload.name,
            slug=slug,
            description=payload.description,
            repo_url=payload.repo_url,
            repository_path=payload.repository_path,
            default_branch=payload.default_branch,
            language=payload.language,
            package_manager=payload.package_manager,
            image_ref=payload.image_ref,
            owner_team=payload.owner_team,
            environment=payload.environment,
            tier=payload.tier,
            tags=payload.tags,
            policy_id=policy_id,
        )
        await self.projects.add(project)
        await self.audit.record(
            action="project.created",
            entity_type="project",
            entity_id=project.id,
            message=f"Registered project {project.name}",
            actor=actor,
            details={"slug": project.slug},
        )
        return project
