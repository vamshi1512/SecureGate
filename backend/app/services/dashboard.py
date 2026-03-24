from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.projects import ProjectRepository
from app.repositories.scans import ScanRepository
from app.schemas.dashboard import (
    CategoryBucketRead,
    ComplianceBucketRead,
    DashboardOverview,
    MetricCardRead,
    RecentScanRead,
    SeverityBucketRead,
    TrendPointRead,
    VulnerableProjectRead,
)
from app.services.presentation import latest_scan, normalize_scan_summary, open_finding_count


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.projects = ProjectRepository(session)
        self.scans = ScanRepository(session)

    async def build_overview(self) -> DashboardOverview:
        projects = await self.projects.list_all()
        recent_scans = await self.scans.list_recent(limit=40)
        latest_scans = [scan for project in projects if (scan := latest_scan(project))]

        severity_totals = defaultdict(int)
        category_totals = defaultdict(int)
        compliance_totals = defaultdict(int)
        vulnerable_projects: list[VulnerableProjectRead] = []
        accepted_risks = 0

        for project in projects:
            scan = latest_scan(project)
            if not scan:
                continue
            summary = normalize_scan_summary(scan.summary)
            accepted_risks += summary.status.accepted_risk
            for key, value in summary.severity.model_dump().items():
                severity_totals[key] += value
            for key, value in summary.category.model_dump().items():
                category_totals[key] += value
            if scan.policy_result:
                compliance_totals[scan.policy_result.value] += 1
            vulnerable_projects.append(
                VulnerableProjectRead(
                    id=project.id,
                    name=project.name,
                    owner_team=project.owner_team,
                    tier=project.tier,
                    risk_score=summary.risk_score,
                    open_findings=open_finding_count(summary),
                    critical_findings=summary.severity.critical,
                    policy_result=scan.policy_result,
                    latest_scan_at=scan.completed_at,
                )
            )

        trend_map: dict[str, dict[str, int]] = defaultdict(lambda: {"critical": 0, "high": 0, "medium": 0, "low": 0})
        for scan in recent_scans:
            if scan.status.value != "completed" or not scan.queued_at:
                continue
            bucket = scan.queued_at.date().isoformat()
            summary = normalize_scan_summary(scan.summary)
            for key in ("critical", "high", "medium", "low"):
                trend_map[bucket][key] += getattr(summary.severity, key)

        ordered_buckets = sorted(trend_map.items())[-8:]
        trend = [
            TrendPointRead(
                timestamp=datetime.fromisoformat(f"{bucket}T00:00:00"),
                critical=values["critical"],
                high=values["high"],
                medium=values["medium"],
                low=values["low"],
            )
            for bucket, values in ordered_buckets
        ]

        total_findings = sum(open_finding_count(normalize_scan_summary(scan.summary)) for scan in latest_scans)
        failed_gates = sum(1 for scan in latest_scans if scan.policy_result and scan.policy_result.value == "fail")
        coverage = round((len(latest_scans) / max(len(projects), 1)) * 100)

        metrics = [
            MetricCardRead(
                label="Open Findings",
                value=str(total_findings),
                delta=f"{severity_totals.get('critical', 0)} critical",
                tone="danger" if severity_totals.get("critical", 0) else "warning",
                hint="Latest scan posture across all onboarded projects.",
            ),
            MetricCardRead(
                label="Policy Failures",
                value=str(failed_gates),
                delta=f"{compliance_totals.get('advisory', 0)} advisory",
                tone="danger" if failed_gates else "success",
                hint="Projects currently blocked by security policy.",
            ),
            MetricCardRead(
                label="Coverage",
                value=f"{coverage}%",
                delta=f"{len(latest_scans)}/{len(projects)} projects",
                tone="info",
                hint="Projects with completed seeded scans.",
            ),
            MetricCardRead(
                label="Accepted Risk",
                value=str(accepted_risks),
                delta="Tracked explicitly",
                tone="warning" if accepted_risks else "info",
                hint="Accepted exceptions remain visible to auditors and operators.",
            ),
        ]

        return DashboardOverview(
            metrics=metrics,
            severity_breakdown=[
                SeverityBucketRead(severity=severity, count=severity_totals.get(severity, 0))
                for severity in ("critical", "high", "medium", "low", "info")
            ],
            category_breakdown=[
                CategoryBucketRead(category=category, count=category_totals.get(category, 0))
                for category in ("code", "dependency", "container", "secret")
            ],
            trend=trend,
            vulnerable_projects=sorted(vulnerable_projects, key=lambda item: item.risk_score, reverse=True)[:5],
            compliance_summary=[
                ComplianceBucketRead(label=label, count=compliance_totals.get(label, 0))
                for label in ("pass", "fail", "advisory")
            ],
            recent_scans=[
                RecentScanRead(
                    id=scan.id,
                    project_name=scan.project.name if scan.project else "",
                    trigger=scan.trigger,
                    policy_result=scan.policy_result,
                    status=scan.status,
                    queued_at=scan.queued_at,
                    summary=normalize_scan_summary(scan.summary),
                )
                for scan in recent_scans[:8]
            ],
        )
