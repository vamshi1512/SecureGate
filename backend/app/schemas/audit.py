from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class AuditEntryRead(BaseModel):
    id: str
    actor_id: str | None
    actor_email: str | None
    action: str
    entity_type: str
    entity_id: str
    message: str
    details: dict
    created_at: datetime

    model_config = {"from_attributes": True}
