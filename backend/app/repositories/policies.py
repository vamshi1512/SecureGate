from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.policy import Policy


class PolicyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[Policy]:
        result = await self.session.execute(select(Policy).order_by(Policy.name))
        return list(result.scalars().all())

    async def get_by_id(self, policy_id: str) -> Policy | None:
        return await self.session.get(Policy, policy_id)

    async def get_first_active(self) -> Policy | None:
        result = await self.session.execute(select(Policy).where(Policy.is_active.is_(True)).order_by(Policy.name))
        return result.scalars().first()

    async def add(self, policy: Policy) -> Policy:
        self.session.add(policy)
        await self.session.flush()
        return policy
