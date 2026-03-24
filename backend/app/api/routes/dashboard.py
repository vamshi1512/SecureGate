from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session
from app.models.user import User
from app.schemas.dashboard import DashboardOverview
from app.services.dashboard import DashboardService


router = APIRouter()


@router.get("/overview", response_model=DashboardOverview)
async def overview(
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> DashboardOverview:
    return await DashboardService(session).build_overview()
