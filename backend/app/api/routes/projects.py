from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.projects import ProjectCreate, ProjectRead
from app.services.presentation import serialize_project
from app.services.projects import ProjectsService


router = APIRouter()


@router.get("", response_model=ListResponse[ProjectRead])
async def list_projects(
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ListResponse[ProjectRead]:
    projects = await ProjectsService(session).list_projects()
    payload = [serialize_project(project) for project in projects]
    return ListResponse(items=payload, total=len(payload))


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    session: AsyncSession = Depends(get_session),
) -> ProjectRead:
    project = await ProjectsService(session).create_project(payload, actor)
    await session.commit()
    return serialize_project(project)
