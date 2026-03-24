from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha1

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.enums import (
    FindingCategory,
    FindingSeverity,
    FindingStatus,
    PolicyMode,
    ProjectEnvironment,
    ProjectTier,
    ScanTrigger,
    UserRole,
)
from app.models.policy import Policy
from app.models.project import Project
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.policies import PolicyCreate
from app.schemas.projects import ProjectCreate
from app.schemas.scans import ScanCreate
from app.services.policies import PoliciesService
from app.services.projects import ProjectsService
from app.services.scans import ScansService


DEMO_USERS = [
    {
        "email": "admin@securegate.dev",
        "full_name": "Riley Chen",
        "role": UserRole.ADMIN,
        "team": "Application Security",
        "password": "Admin123!",
    },
    {
        "email": "analyst@securegate.dev",
        "full_name": "Jordan Patel",
        "role": UserRole.ANALYST,
        "team": "Platform Security",
        "password": "Analyst123!",
    },
    {
        "email": "viewer@securegate.dev",
        "full_name": "Mina Alvarez",
        "role": UserRole.VIEWER,
        "team": "Engineering Leadership",
        "password": "Viewer123!",
    },
    {
        "email": "owner@securegate.dev",
        "full_name": "Casey Morgan",
        "role": UserRole.ANALYST,
        "team": "Service Ownership",
        "password": "Owner123!",
    },
]

DEMO_POLICIES = [
    PolicyCreate(
        name="Production Release Gate",
        description="Blocks delivery when critical, secret, or excessive high-severity findings are present.",
        mode=PolicyMode.BLOCKING,
        critical_threshold=0,
        high_threshold=2,
        medium_threshold=8,
        secret_threshold=0,
        fail_on_reachable_critical=True,
        fail_on_new_critical=True,
        is_active=True,
    ),
    PolicyCreate(
        name="Advisory Baseline",
        description="Flags posture regressions for internal tooling without blocking delivery.",
        mode=PolicyMode.ADVISORY,
        critical_threshold=0,
        high_threshold=4,
        medium_threshold=12,
        secret_threshold=0,
        fail_on_reachable_critical=False,
        fail_on_new_critical=False,
        is_active=True,
    ),
]

DEMO_PROJECTS = [
    ProjectCreate(
        name="Checkout Core",
        slug="checkout-core",
        description="Python transaction service with fraud hooks, lockfile drift, and image hardening debt.",
        repo_url="https://github.com/example/checkout-core",
        repository_path="demo-assets/repos/checkout-core",
        default_branch="main",
        language="Python",
        package_manager="pip",
        image_ref="ghcr.io/example/checkout-core:1.9.2",
        owner_team="Payments Security",
        environment=ProjectEnvironment.PRODUCTION,
        tier=ProjectTier.TIER_0,
        tags=["pci", "payments", "python"],
    ),
    ProjectCreate(
        name="Identity Broker",
        slug="identity-broker",
        description="Go auth edge with bootstrap shortcuts and sensitive broker credentials.",
        repo_url="https://github.com/example/identity-broker",
        repository_path="demo-assets/repos/identity-broker",
        default_branch="main",
        language="Go",
        package_manager="go modules",
        image_ref="ghcr.io/example/identity-broker:3.1.4",
        owner_team="Identity Platform",
        environment=ProjectEnvironment.PRODUCTION,
        tier=ProjectTier.TIER_0,
        tags=["identity", "go", "auth"],
    ),
    ProjectCreate(
        name="Supply Chain Builder",
        slug="supply-chain-builder",
        description="Artifact build service with template execution risk and remote Dockerfile fetches.",
        repo_url="https://github.com/example/supply-chain-builder",
        repository_path="demo-assets/repos/supply-chain-builder",
        default_branch="main",
        language="Python",
        package_manager="pip",
        image_ref="ghcr.io/example/supply-chain-builder:0.14.0",
        owner_team="Build Systems",
        environment=ProjectEnvironment.STAGING,
        tier=ProjectTier.TIER_1,
        tags=["supply-chain", "builder", "python"],
    ),
    ProjectCreate(
        name="Ops Portal",
        slug="ops-portal",
        description="Admin frontend with legacy client-side rendering patterns and stale npm dependencies.",
        repo_url="https://github.com/example/ops-portal",
        repository_path="demo-assets/repos/ops-portal",
        default_branch="main",
        language="TypeScript",
        package_manager="npm",
        image_ref="ghcr.io/example/ops-portal:7.4.1",
        owner_team="Internal Platform",
        environment=ProjectEnvironment.PRODUCTION,
        tier=ProjectTier.TIER_1,
        tags=["frontend", "admin", "typescript"],
    ),
]

TRAJECTORIES = {
    "checkout-core": [0.55, 0.72, 0.82, 1.0],
    "identity-broker": [0.7, 0.9, 0.78, 1.0],
    "supply-chain-builder": [0.48, 0.62, 0.74, 1.0],
    "ops-portal": [0.52, 0.65, 0.88, 1.0],
}

OFFSETS_DAYS = [24, 16, 8, 0]
SCAN_TRIGGERS = [
    ScanTrigger.SCHEDULED,
    ScanTrigger.CI,
    ScanTrigger.SCHEDULED,
    ScanTrigger.MANUAL,
]
SCAN_PROFILES = ["quick", "delta", "delta", "full"]
PROJECT_BRANCHES = {
    "checkout-core": "release/2026.03",
    "identity-broker": "main",
    "supply-chain-builder": "hardening/sandboxed-builds",
    "ops-portal": "main",
}
PROJECT_TIMELINES = {
    "checkout-core": {"hour": 8, "minute": 18},
    "identity-broker": {"hour": 9, "minute": 42},
    "supply-chain-builder": {"hour": 11, "minute": 6},
    "ops-portal": {"hour": 14, "minute": 27},
}


class DemoService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.projects_service = ProjectsService(session)
        self.policies_service = PoliciesService(session)
        self.scans_service = ScansService(session)

    async def seed(self) -> None:
        project_count = await self.session.scalar(select(func.count(Project.id)))
        user_count = await self.session.scalar(select(func.count(User.id)))
        if project_count and user_count:
            return

        actor_map = await self._seed_users()
        policy_map = await self._seed_policies(actor_map["admin@securegate.dev"])
        projects = await self._seed_projects(actor_map["admin@securegate.dev"], policy_map)
        await self._seed_scans(projects, actor_map)
        await self.session.commit()

    async def _seed_users(self) -> dict[str, User]:
        actors: dict[str, User] = {}
        for item in DEMO_USERS:
            existing = await self.users.get_by_email(item["email"])
            if existing:
                actors[item["email"]] = existing
                continue
            user = User(
                email=item["email"],
                full_name=item["full_name"],
                role=item["role"],
                team=item["team"],
                password_hash=hash_password(item["password"]),
                is_active=True,
            )
            await self.users.add(user)
            actors[item["email"]] = user
        return actors

    async def _seed_policies(self, actor: User) -> dict[str, Policy]:
        policies: dict[str, Policy] = {}
        for payload in DEMO_POLICIES:
            existing = await self.session.execute(select(Policy).where(Policy.name == payload.name))
            policy = existing.scalar_one_or_none()
            if policy is None:
                policy = await self.policies_service.create_policy(payload, actor)
            policies[policy.name] = policy
        return policies

    async def _seed_projects(self, actor: User, policy_map: dict[str, Policy]) -> list[Project]:
        projects: list[Project] = []
        for payload in DEMO_PROJECTS:
            payload.policy_id = (
                policy_map["Production Release Gate"].id
                if payload.environment == ProjectEnvironment.PRODUCTION
                else policy_map["Advisory Baseline"].id
            )
            project = await self.projects_service.create_project(payload, actor)
            projects.append(project)
        return projects

    async def _seed_scans(self, projects: list[Project], actors: dict[str, User]) -> None:
        admin = actors["admin@securegate.dev"]
        analyst = actors["analyst@securegate.dev"]
        owner = actors["owner@securegate.dev"]
        for project in projects:
            previous_scan = None
            for index, offset in enumerate(OFFSETS_DAYS):
                scan = await self.scans_service.create_scan(
                    ScanCreate(
                        project_id=project.id,
                        trigger=SCAN_TRIGGERS[index],
                        git_ref=PROJECT_BRANCHES.get(project.slug, project.default_branch),
                        commit_sha=self._commit_sha(project.slug, index),
                        scanner_profile=SCAN_PROFILES[index],
                    ),
                    admin,
                    execute_inline=True,
                    auto_commit=False,
                )
                keep = self._selected_fingerprints(project.slug, scan, index)
                for finding in list(scan.findings):
                    if finding.fingerprint not in keep:
                        await self.session.delete(finding)
                scan.findings = [finding for finding in scan.findings if finding.fingerprint in keep]

                timeline = PROJECT_TIMELINES.get(project.slug, {"hour": 9, "minute": 0})
                snapshot_at = (datetime.now(timezone.utc) - timedelta(days=offset)).replace(
                    hour=timeline["hour"],
                    minute=timeline["minute"],
                    second=0,
                    microsecond=0,
                )
                scan.queued_at = snapshot_at
                scan.started_at = snapshot_at + timedelta(minutes=1 + index)
                scan.completed_at = scan.started_at + timedelta(minutes=4 + (index % 3))
                for finding in scan.findings:
                    if finding.first_seen_at > scan.queued_at:
                        finding.first_seen_at = scan.queued_at
                    finding.last_seen_at = scan.completed_at

                if index == len(OFFSETS_DAYS) - 1:
                    self._apply_latest_statuses(project.slug, scan, analyst, owner)

                await self.scans_service.recalculate_scan(scan, previous_scan)
                previous_scan = scan

    def _commit_sha(self, slug: str, index: int) -> str:
        return sha1(f"{slug}:{OFFSETS_DAYS[index]}".encode("utf-8")).hexdigest()[:12]

    def _selected_fingerprints(self, slug: str, scan, index: int) -> set[str]:
        ratio = TRAJECTORIES[slug][index]
        if ratio >= 1.0:
            return {finding.fingerprint for finding in scan.findings}

        kept: set[str] = set()
        for finding in scan.findings:
            score = (int(sha1(f"{slug}:{index}:{finding.fingerprint}".encode("utf-8")).hexdigest()[:8], 16) % 1000) / 1000
            if score <= ratio:
                kept.add(finding.fingerprint)
        if not kept and scan.findings:
            kept.add(scan.findings[0].fingerprint)
        return kept

    def _apply_latest_statuses(self, slug: str, scan, analyst: User, owner: User) -> None:
        if slug == "checkout-core":
            for finding in scan.findings:
                if finding.severity == FindingSeverity.CRITICAL:
                    finding.status = FindingStatus.IN_REVIEW
                    finding.owner_id = owner.id
                    finding.remediation_notes = (
                        "Payments team prepared a patch branch and is validating replay protection around the vulnerable code path."
                    )
                    break
        if slug == "identity-broker":
            for finding in scan.findings:
                if finding.category == FindingCategory.SECRET:
                    finding.status = FindingStatus.RESOLVED
                    finding.owner_id = analyst.id
                    finding.remediation_notes = (
                        "Leaked bootstrap credential rotated in Vault and rollout verified in staging before production deploy."
                    )
                    break
        if slug == "supply-chain-builder":
            for finding in scan.findings:
                if finding.category == FindingCategory.CONTAINER:
                    finding.status = FindingStatus.ACCEPTED_RISK
                    finding.accepted_reason = "Builder image is pinned until base image requalification is complete."
                    finding.owner_id = analyst.id
                    finding.remediation_notes = "Exception approved by platform security until the next controlled image rebuild window."
                    break
        if slug == "ops-portal":
            for finding in scan.findings:
                if finding.category == FindingCategory.DEPENDENCY:
                    finding.status = FindingStatus.IN_REVIEW
                    finding.owner_id = owner.id
                    finding.remediation_notes = "Frontend team is validating lockfile updates against legacy plugins."
                    break
