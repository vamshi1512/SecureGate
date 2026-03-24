from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.policies import PolicyCreate, PolicyRead
from app.services.policies import PoliciesService


router = APIRouter()


@router.get("", response_model=ListResponse[PolicyRead])
async def list_policies(
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ListResponse[PolicyRead]:
    policies = await PoliciesService(session).list_policies()
    return ListResponse(items=[PolicyRead.model_validate(policy) for policy in policies], total=len(policies))


@router.post("", response_model=PolicyRead, status_code=status.HTTP_201_CREATED)
async def create_policy(
    payload: PolicyCreate,
    actor: User = Depends(require_roles(UserRole.ADMIN)),
    session: AsyncSession = Depends(get_session),
) -> PolicyRead:
    policy = await PoliciesService(session).create_policy(payload, actor)
    await session.commit()
    return PolicyRead.model_validate(policy)
