from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.audit import AuditEntryRead
from app.schemas.common import ListResponse
from app.services.audit import AuditService


router = APIRouter()


@router.get("", response_model=ListResponse[AuditEntryRead])
async def list_audit_entries(
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    session: AsyncSession = Depends(get_session),
) -> ListResponse[AuditEntryRead]:
    items = await AuditService(session).list_recent(limit=120)
    payload = [AuditEntryRead.model_validate(item) for item in items]
    return ListResponse(items=payload, total=len(payload))
