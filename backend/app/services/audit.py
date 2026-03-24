from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog
from app.models.user import User
from app.repositories.audit import AuditRepository


class AuditService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = AuditRepository(session)

    async def record(
        self,
        action: str,
        entity_type: str,
        entity_id: str,
        message: str,
        actor: User | None = None,
        details: dict | None = None,
    ) -> AuditLog:
        log = AuditLog(
            actor_id=actor.id if actor else None,
            actor_email=actor.email if actor else None,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            message=message,
            details=details or {},
        )
        return await self.repository.add(log)

    async def list_recent(self, limit: int = 100) -> list[AuditLog]:
        return await self.repository.list_recent(limit=limit)
