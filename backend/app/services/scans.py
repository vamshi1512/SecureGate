from __future__ import annotations

from collections import OrderedDict
from datetime import timedelta

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.errors import ApiError
from app.models.enums import FindingStatus, PolicyResult, ScanStatus
from app.models.finding import Finding
from app.models.policy import Policy
from app.models.project import Project
from app.models.scan import ScanRun
from app.models.user import User
from app.repositories.policies import PolicyRepository
from app.repositories.projects import ProjectRepository
from app.repositories.scans import ScanRepository
from app.scanners.base import ScannerContext
from app.scanners.orchestrator import ScanOrchestrator
from app.schemas.scans import ScanComparisonItem, ScanComparisonRead, ScanCreate
from app.services.audit import AuditService
from app.services.policy_engine import PolicyEngine
from app.services.presentation import ensure_utc, stage_summaries_from_findings, summarize_findings


class ScansService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.scan_repository = ScanRepository(session)
        self.project_repository = ProjectRepository(session)
        self.policy_repository = PolicyRepository(session)
        self.audit = AuditService(session)
        self.orchestrator = ScanOrchestrator()
        self.policy_engine = PolicyEngine()

    async def list_scans(self, project_id: str | None = None, limit: int = 50) -> list[ScanRun]:
        if project_id:
            return await self.scan_repository.list_for_project(project_id, limit=limit)
        return await self.scan_repository.list_recent(limit=limit)

    async def get_scan(self, scan_id: str) -> ScanRun:
        scan = await self._load_scan(scan_id)
        if not scan:
            raise ApiError("scan_not_found", "Scan run not found", status_code=404)
        return scan

    async def create_scan(
        self,
        payload: ScanCreate,
        actor: User | None,
        *,
        execute_inline: bool | None = None,
        auto_commit: bool = True,
    ) -> ScanRun:
        project = await self.project_repository.get_by_id(payload.project_id)
        if not project:
            raise ApiError("project_not_found", "Project not found", status_code=404)

        scan = ScanRun(
            project_id=project.id,
            triggered_by_id=actor.id if actor else None,
            status=ScanStatus.QUEUED,
            trigger=payload.trigger,
            git_ref=payload.git_ref,
            commit_sha=payload.commit_sha,
            image_ref=project.image_ref,
            scanner_profile=payload.scanner_profile,
        )
        await self.scan_repository.add(scan)
        await self.audit.record(
            action="scan.queued",
            entity_type="scan",
            entity_id=scan.id,
            message=f"Queued {payload.trigger.value} scan for {project.name}",
            actor=actor,
            details={"project_id": project.id, "trigger": payload.trigger.value},
        )

        settings = get_settings()
        if execute_inline is None:
            execute_inline = settings.task_mode == "inline"

        if execute_inline:
            await self.execute_scan(scan.id, actor=actor)
        else:
            from app.tasks.jobs import enqueue_scan

            enqueue_scan(scan.id)

        if auto_commit:
            await self.session.commit()
        return await self.get_scan(scan.id)

    async def execute_scan(self, scan_id: str, actor: User | None = None) -> ScanRun:
        scan = await self.get_scan(scan_id)
        if scan.status == ScanStatus.COMPLETED and scan.findings:
            return scan

        scan.status = ScanStatus.RUNNING
        scan.started_at = scan.queued_at
        await self.session.flush()

        try:
            project = scan.project
            policy = await self._policy_for_project(project)
            previous_scan = await self._previous_scan(project.id, scan.id)
            previous_lookup = {finding.fingerprint: finding for finding in previous_scan.findings} if previous_scan else {}
            previous_fingerprints = set(previous_lookup.keys())

            stages = await self.orchestrator.run(
                ScannerContext(
                    project=project,
                    git_ref=scan.git_ref,
                    commit_sha=scan.commit_sha,
                    image_ref=scan.image_ref,
                    scan_cli_enabled=get_settings().scan_cli_enabled,
                )
            )
            findings = self._materialize_findings(scan, stages, previous_lookup)
            self.session.add_all(findings)
            await self.session.flush()

            evaluation = self.policy_engine.evaluate(policy, findings, previous_fingerprints)
            scan.completed_at = scan.started_at + timedelta(minutes=4)
            scan.duration_seconds = int((scan.completed_at - scan.started_at).total_seconds())
            scan.status = ScanStatus.COMPLETED
            scan.summary = summarize_findings(findings)
            scan.stage_summaries = [stage.to_summary() for stage in stages]
            scan.policy_result = evaluation.result
            scan.policy_details = evaluation.details
            scan.blocking_reason = evaluation.blocking_reason

            await self.audit.record(
                action="scan.completed",
                entity_type="scan",
                entity_id=scan.id,
                message=f"Completed scan for {project.name}",
                actor=actor,
                details={
                    "policy_result": evaluation.result.value,
                    "total_findings": scan.summary.get("total_findings", 0),
                },
            )
            await self.session.flush()
            return await self.get_scan(scan.id)
        except Exception as exc:  # noqa: BLE001
            scan.status = ScanStatus.FAILED
            scan.error_message = str(exc)
            scan.completed_at = scan.started_at
            await self.audit.record(
                action="scan.failed",
                entity_type="scan",
                entity_id=scan.id,
                message=f"Scan failed for {scan.project.name if scan.project else scan.project_id}",
                actor=actor,
                details={"error": str(exc)},
            )
            raise

    async def compare_scan(self, scan_id: str, baseline_id: str | None = None) -> ScanComparisonRead:
        scan = await self.get_scan(scan_id)
        baseline = await self.get_scan(baseline_id) if baseline_id else await self._previous_scan(scan.project_id, scan.id)
        current_map = OrderedDict((finding.fingerprint, finding) for finding in scan.findings)
        baseline_map = OrderedDict((finding.fingerprint, finding) for finding in baseline.findings) if baseline else OrderedDict()

        new_fingerprints = [fingerprint for fingerprint in current_map if fingerprint not in baseline_map]
        resolved_fingerprints = [fingerprint for fingerprint in baseline_map if fingerprint not in current_map]
        persistent_count = len(set(current_map).intersection(baseline_map))

        return ScanComparisonRead(
            scan_id=scan.id,
            baseline_id=baseline.id if baseline else None,
            new_count=len(new_fingerprints),
            resolved_count=len(resolved_fingerprints),
            persistent_count=persistent_count,
            new_findings=[self._comparison_item(current_map[fingerprint]) for fingerprint in new_fingerprints[:5]],
            resolved_findings=[self._comparison_item(baseline_map[fingerprint]) for fingerprint in resolved_fingerprints[:5]],
        )

    async def recalculate_scan(self, scan: ScanRun, previous_scan: ScanRun | None = None) -> None:
        policy = await self._policy_for_project(scan.project)
        previous_fingerprints = {finding.fingerprint for finding in previous_scan.findings} if previous_scan else set()
        scan.summary = summarize_findings(scan.findings)
        scan.stage_summaries = stage_summaries_from_findings(scan.findings)
        evaluation = self.policy_engine.evaluate(policy, scan.findings, previous_fingerprints)
        scan.policy_result = evaluation.result
        scan.policy_details = evaluation.details
        scan.blocking_reason = evaluation.blocking_reason
        if scan.completed_at and scan.started_at:
            scan.duration_seconds = int((scan.completed_at - scan.started_at).total_seconds())

    async def _policy_for_project(self, project: Project) -> Policy:
        if project.policy:
            return project.policy
        policy = await self.policy_repository.get_first_active()
        if not policy:
            raise ApiError("policy_missing", "No active policy configured", status_code=500)
        return policy

    async def _load_scan(self, scan_id: str | None) -> ScanRun | None:
        if not scan_id:
            return None
        result = await self.session.execute(
            select(ScanRun)
            .options(
                selectinload(ScanRun.project).selectinload(Project.policy),
                selectinload(ScanRun.triggered_by),
                selectinload(ScanRun.findings).selectinload(Finding.owner),
                selectinload(ScanRun.findings).selectinload(Finding.project),
            )
            .where(ScanRun.id == scan_id)
        )
        return result.scalar_one_or_none()

    async def _previous_scan(self, project_id: str, current_scan_id: str) -> ScanRun | None:
        current = await self._load_scan(current_scan_id)
        if not current:
            return None
        result = await self.session.execute(
            select(ScanRun)
            .options(
                selectinload(ScanRun.project).selectinload(Project.policy),
                selectinload(ScanRun.findings).selectinload(Finding.owner),
                selectinload(ScanRun.findings).selectinload(Finding.project),
            )
            .where(ScanRun.project_id == project_id, ScanRun.id != current_scan_id)
            .order_by(desc(ScanRun.queued_at))
        )
        current_queued = ensure_utc(current.queued_at)
        scans = [scan for scan in result.scalars().unique().all() if ensure_utc(scan.queued_at) <= current_queued]
        return scans[0] if scans else None

    def _materialize_findings(self, scan: ScanRun, stages, previous_lookup: dict[str, Finding]) -> list[Finding]:
        findings: list[Finding] = []
        for stage in stages:
            for blueprint in stage.findings:
                previous = previous_lookup.get(blueprint.fingerprint)
                status = FindingStatus.OPEN
                owner_id = None
                remediation_notes = ""
                accepted_reason = None
                if previous and previous.status in {FindingStatus.ACCEPTED_RISK, FindingStatus.IN_REVIEW}:
                    status = previous.status
                    owner_id = previous.owner_id
                    remediation_notes = previous.remediation_notes
                    accepted_reason = previous.accepted_reason
                finding = Finding(
                    project_id=scan.project_id,
                    scan_run_id=scan.id,
                    owner_id=owner_id,
                    fingerprint=blueprint.fingerprint,
                    title=blueprint.title,
                    description=blueprint.description,
                    severity=blueprint.severity,
                    category=blueprint.category,
                    scanner=blueprint.scanner,
                    rule_id=blueprint.rule_id,
                    status=status,
                    file_path=blueprint.file_path,
                    line_start=blueprint.line_start,
                    line_end=blueprint.line_end,
                    package_name=blueprint.package_name,
                    package_version=blueprint.package_version,
                    fix_version=blueprint.fix_version,
                    cve=blueprint.cve,
                    cvss_score=blueprint.cvss_score,
                    epss_score=blueprint.epss_score,
                    is_reachable=blueprint.is_reachable,
                    evidence=blueprint.evidence,
                    remediation=blueprint.remediation,
                    remediation_notes=remediation_notes,
                    accepted_reason=accepted_reason,
                    first_seen_at=previous.first_seen_at if previous else scan.queued_at,
                    last_seen_at=scan.queued_at,
                )
                finding.project = scan.project
                findings.append(finding)
        return findings

    def _comparison_item(self, finding: Finding) -> ScanComparisonItem:
        return ScanComparisonItem(
            fingerprint=finding.fingerprint,
            title=finding.title,
            severity=finding.severity.value,
            category=finding.category.value,
            project_name=finding.project.name if finding.project else "",
        )
