from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_session, require_roles
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.auth import AuthSession, LoginRequest, UserRead
from app.schemas.common import ListResponse
from app.services.auth import AuthService


router = APIRouter()


@router.post("/login", response_model=AuthSession, status_code=status.HTTP_200_OK)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_session)) -> AuthSession:
    token, user = await AuthService(session).authenticate(payload.email, payload.password)
    return AuthSession(access_token=token, user=UserRead.model_validate(user))


@router.get("/me", response_model=UserRead)
async def me(user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(user)


@router.get("/users", response_model=ListResponse[UserRead])
async def list_users(
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    session: AsyncSession = Depends(get_session),
) -> ListResponse[UserRead]:
    users = await AuthService(session).list_users()
    return ListResponse(items=[UserRead.model_validate(user) for user in users], total=len(users))
