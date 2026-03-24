from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Iterable, Mapping

from app.models.enums import FindingCategory, FindingSeverity
from app.models.finding import Finding
from app.models.project import Project
from app.models.scan import ScanRun
from app.models.user import User
from app.schemas.auth import UserRead
from app.schemas.findings import FindingRead
from app.schemas.projects import ProjectRead
from app.schemas.scans import ScanRead, StageSummaryRead
from app.schemas.summary import CategorySummaryRead, ScanSummaryRead, SeveritySummaryRead, StatusSummaryRead


SEVERITY_ORDER = [
    FindingSeverity.CRITICAL,
    FindingSeverity.HIGH,
    FindingSeverity.MEDIUM,
    FindingSeverity.LOW,
    FindingSeverity.INFO,
]
SEVERITY_WEIGHTS = {
    FindingSeverity.CRITICAL: 25,
    FindingSeverity.HIGH: 12,
    FindingSeverity.MEDIUM: 5,
    FindingSeverity.LOW: 2,
    FindingSeverity.INFO: 1,
}


def ensure_utc(value: datetime | None) -> datetime:
    if value is None:
        return datetime.min.replace(tzinfo=timezone.utc)
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def severity_key(finding: Finding) -> int:
    return SEVERITY_ORDER.index(finding.severity) if finding.severity in SEVERITY_ORDER else len(SEVERITY_ORDER)


def summarize_findings(findings: Iterable[Finding]) -> dict:
    items = list(findings)
    severity_counts = Counter(finding.severity.value for finding in items)
    category_counts = Counter(finding.category.value for finding in items)
    status_counts = Counter(finding.status.value for finding in items)
    risk_score = min(
        100,
        sum(
            SEVERITY_WEIGHTS.get(finding.severity, 0)
            for finding in items
            if finding.status.value not in {"accepted_risk", "resolved"}
        ),
    )
    return ScanSummaryRead(
        total_findings=len(items),
        severity=SeveritySummaryRead(**{severity.value: severity_counts.get(severity.value, 0) for severity in SEVERITY_ORDER}),
        category=CategorySummaryRead(
            **{
                category.value: category_counts.get(category.value, 0)
                for category in (
                    FindingCategory.CODE,
                    FindingCategory.DEPENDENCY,
                    FindingCategory.CONTAINER,
                    FindingCategory.SECRET,
                )
            }
        ),
        status=StatusSummaryRead(
            **{
                "open": status_counts.get("open", 0),
                "in_review": status_counts.get("in_review", 0),
                "resolved": status_counts.get("resolved", 0),
                "accepted_risk": status_counts.get("accepted_risk", 0),
            }
        ),
        risk_score=risk_score,
    ).model_dump()


def stage_summaries_from_findings(findings: Iterable[Finding]) -> list[dict]:
    items = list(findings)
    stage_map = {
        "code": ("Code Scan", FindingCategory.CODE),
        "dependency": ("Dependency Scan", FindingCategory.DEPENDENCY),
        "container": ("Container Scan", FindingCategory.CONTAINER),
        "secret": ("Secret Scan", FindingCategory.SECRET),
    }
    summaries: list[dict] = []
    for key, (label, category) in stage_map.items():
        count = sum(1 for finding in items if finding.category == category)
        summaries.append(
            StageSummaryRead(
                key=key,
                label=label,
                finding_count=count,
                detail=f"{count} {category.value} findings",
                status="completed",
            ).model_dump()
        )
    return summaries


def normalize_scan_summary(summary: Mapping[str, object] | None) -> ScanSummaryRead:
    if not summary:
        return ScanSummaryRead()
    return ScanSummaryRead.model_validate(summary)


def open_finding_count(summary: ScanSummaryRead) -> int:
    return summary.status.open + summary.status.in_review + summary.status.accepted_risk


def serialize_user(user: User) -> UserRead:
    return UserRead.model_validate(user)


def latest_scan(project: Project) -> ScanRun | None:
    if not project.scan_runs:
        return None
    return max(project.scan_runs, key=lambda scan: ensure_utc(scan.queued_at))


def serialize_project(project: Project) -> ProjectRead:
    scan = latest_scan(project)
    summary = normalize_scan_summary(scan.summary if scan else None)
    return ProjectRead(
        id=project.id,
        name=project.name,
        slug=project.slug,
        description=project.description,
        repo_url=project.repo_url,
        repository_path=project.repository_path,
        default_branch=project.default_branch,
        language=project.language,
        package_manager=project.package_manager,
        image_ref=project.image_ref,
        owner_team=project.owner_team,
        environment=project.environment,
        tier=project.tier,
        tags=project.tags,
        policy_id=project.policy_id,
        policy_name=project.policy.name if project.policy else None,
        open_findings=open_finding_count(summary),
        critical_findings=summary.severity.critical,
        risk_score=summary.risk_score,
        latest_scan_id=scan.id if scan else None,
        latest_scan_status=scan.status if scan else None,
        latest_policy_result=scan.policy_result if scan else None,
        latest_scan_at=scan.completed_at if scan else None,
    )


def serialize_scan(scan: ScanRun) -> ScanRead:
    return ScanRead(
        id=scan.id,
        project_id=scan.project_id,
        project_name=scan.project.name if scan.project else "",
        status=scan.status,
        trigger=scan.trigger,
        git_ref=scan.git_ref,
        commit_sha=scan.commit_sha,
        scanner_profile=scan.scanner_profile,
        queued_at=scan.queued_at,
        started_at=scan.started_at,
        completed_at=scan.completed_at,
        duration_seconds=scan.duration_seconds,
        policy_result=scan.policy_result,
        blocking_reason=scan.blocking_reason,
        summary=normalize_scan_summary(scan.summary),
        stage_summaries=[StageSummaryRead.model_validate(item) for item in (scan.stage_summaries or [])],
    )


def serialize_finding(finding: Finding) -> FindingRead:
    return FindingRead(
        id=finding.id,
        project_id=finding.project_id,
        scan_run_id=finding.scan_run_id,
        project_name=finding.project.name if finding.project else "",
        fingerprint=finding.fingerprint,
        title=finding.title,
        description=finding.description,
        severity=finding.severity,
        category=finding.category,
        scanner=finding.scanner,
        rule_id=finding.rule_id,
        status=finding.status,
        file_path=finding.file_path,
        line_start=finding.line_start,
        line_end=finding.line_end,
        package_name=finding.package_name,
        package_version=finding.package_version,
        fix_version=finding.fix_version,
        cve=finding.cve,
        cvss_score=finding.cvss_score,
        epss_score=finding.epss_score,
        is_reachable=finding.is_reachable,
        remediation=finding.remediation,
        remediation_notes=finding.remediation_notes,
        accepted_reason=finding.accepted_reason,
        evidence=finding.evidence,
        first_seen_at=finding.first_seen_at,
        last_seen_at=finding.last_seen_at,
        owner=serialize_user(finding.owner) if finding.owner else None,
    )
