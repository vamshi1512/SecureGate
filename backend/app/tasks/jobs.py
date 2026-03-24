from __future__ import annotations

import asyncio

from app.db.session import get_session_factory
from app.services.scans import ScansService
from app.tasks.celery_app import celery_app


async def _run_scan(scan_id: str) -> None:
    async with get_session_factory()() as session:
        await ScansService(session).execute_scan(scan_id)
        await session.commit()


@celery_app.task(name="securegate.scans.execute")
def run_scan(scan_id: str) -> None:
    asyncio.run(_run_scan(scan_id))


def enqueue_scan(scan_id: str) -> None:
    run_scan.delay(scan_id)
