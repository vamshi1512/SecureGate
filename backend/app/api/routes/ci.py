from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.ci import PipelineSimulationRead, PipelineSimulationRequest
from app.services.ci import CIService


router = APIRouter()


@router.post("/simulate", response_model=PipelineSimulationRead)
async def simulate_pipeline(
    payload: PipelineSimulationRequest,
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    session: AsyncSession = Depends(get_session),
) -> PipelineSimulationRead:
    response = await CIService(session).simulate(payload, actor)
    await session.commit()
    return response
