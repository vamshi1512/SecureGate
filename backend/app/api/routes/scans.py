from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.scans import ScanComparisonRead, ScanCreate, ScanRead
from app.services.presentation import serialize_scan
from app.services.scans import ScansService


router = APIRouter()


@router.get("", response_model=ListResponse[ScanRead])
async def list_scans(
    project_id: str | None = Query(default=None),
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ListResponse[ScanRead]:
    scans = await ScansService(session).list_scans(project_id=project_id)
    payload = [serialize_scan(scan) for scan in scans]
    return ListResponse(items=payload, total=len(payload))


@router.post("", response_model=ScanRead, status_code=status.HTTP_201_CREATED)
async def create_scan(
    payload: ScanCreate,
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    session: AsyncSession = Depends(get_session),
) -> ScanRead:
    scan = await ScansService(session).create_scan(payload, actor)
    return serialize_scan(scan)


@router.get("/{scan_id}", response_model=ScanRead)
async def get_scan(
    scan_id: str,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ScanRead:
    scan = await ScansService(session).get_scan(scan_id)
    return serialize_scan(scan)


@router.get("/{scan_id}/compare", response_model=ScanComparisonRead)
async def compare_scan(
    scan_id: str,
    baseline_id: str | None = Query(default=None),
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ScanComparisonRead:
    return await ScansService(session).compare_scan(scan_id, baseline_id=baseline_id)
