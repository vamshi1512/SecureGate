from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import audit, auth, ci, dashboard, findings, policies, projects, scans, system


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(scans.router, prefix="/scans", tags=["scans"])
api_router.include_router(findings.router, prefix="/findings", tags=["findings"])
api_router.include_router(policies.router, prefix="/policies", tags=["policies"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])
api_router.include_router(ci.router, prefix="/ci", tags=["ci"])
api_router.include_router(system.router, prefix="/system", tags=["system"])
