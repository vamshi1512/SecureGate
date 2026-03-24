from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.policy import Policy
from app.models.user import User
from app.repositories.policies import PolicyRepository
from app.schemas.policies import PolicyCreate
from app.services.audit import AuditService


class PoliciesService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = PolicyRepository(session)
        self.audit = AuditService(session)

    async def list_policies(self) -> list[Policy]:
        return await self.repository.list_all()

    async def create_policy(self, payload: PolicyCreate, actor: User | None) -> Policy:
        policy = Policy(
            name=payload.name,
            description=payload.description,
            mode=payload.mode,
            critical_threshold=payload.critical_threshold,
            high_threshold=payload.high_threshold,
            medium_threshold=payload.medium_threshold,
            secret_threshold=payload.secret_threshold,
            fail_on_reachable_critical=payload.fail_on_reachable_critical,
            fail_on_new_critical=payload.fail_on_new_critical,
            is_active=payload.is_active,
        )
        await self.repository.add(policy)
        await self.audit.record(
            action="policy.created",
            entity_type="policy",
            entity_id=policy.id,
            message=f"Created policy {policy.name}",
            actor=actor,
            details={"mode": policy.mode.value},
        )
        return policy
