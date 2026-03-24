from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import FindingCategory, FindingSeverity, FindingStatus, UserRole
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.findings import FindingRead, FindingUpdate
from app.services.findings import FindingsService
from app.services.presentation import serialize_finding


router = APIRouter()


@router.get("", response_model=ListResponse[FindingRead])
async def list_findings(
    severity: FindingSeverity | None = Query(default=None),
    category: FindingCategory | None = Query(default=None),
    status: FindingStatus | None = Query(default=None),
    project_id: str | None = Query(default=None),
    search: str | None = Query(default=None),
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ListResponse[FindingRead]:
    findings = await FindingsService(session).list_findings(
        severity=severity,
        category=category,
        status=status,
        project_id=project_id,
        search=search,
    )
    payload = [serialize_finding(finding) for finding in findings]
    return ListResponse(items=payload, total=len(payload))


@router.patch("/{finding_id}", response_model=FindingRead)
async def update_finding(
    finding_id: str,
    payload: FindingUpdate,
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    session: AsyncSession = Depends(get_session),
) -> FindingRead:
    finding = await FindingsService(session).update_finding(finding_id, payload, actor)
    await session.commit()
    return serialize_finding(finding)
