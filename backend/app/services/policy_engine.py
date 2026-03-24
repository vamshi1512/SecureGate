from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from app.models.enums import FindingCategory, FindingSeverity, FindingStatus, PolicyMode, PolicyResult


@dataclass(slots=True)
class PolicyEvaluation:
    result: PolicyResult
    blocking_reason: str | None
    details: dict


class PolicyEngine:
    def evaluate(self, policy, findings: Iterable, previous_fingerprints: set[str] | None = None) -> PolicyEvaluation:
        previous_fingerprints = previous_fingerprints or set()
        active_findings = [
            finding
            for finding in findings
            if finding.status not in {FindingStatus.ACCEPTED_RISK, FindingStatus.RESOLVED}
        ]
        severity_counts = {
            severity.value: sum(1 for finding in active_findings if finding.severity == severity)
            for severity in FindingSeverity
        }
        secret_count = sum(1 for finding in active_findings if finding.category == FindingCategory.SECRET)
        reachable_critical = sum(
            1 for finding in active_findings if finding.severity == FindingSeverity.CRITICAL and finding.is_reachable
        )
        new_critical = sum(
            1
            for finding in active_findings
            if finding.severity == FindingSeverity.CRITICAL and finding.fingerprint not in previous_fingerprints
        )

        triggered_rules: list[str] = []
        if severity_counts["critical"] > policy.critical_threshold:
            triggered_rules.append(
                f"critical findings {severity_counts['critical']} exceed threshold {policy.critical_threshold}"
            )
        if severity_counts["high"] > policy.high_threshold:
            triggered_rules.append(f"high findings {severity_counts['high']} exceed threshold {policy.high_threshold}")
        if severity_counts["medium"] > policy.medium_threshold:
            triggered_rules.append(
                f"medium findings {severity_counts['medium']} exceed threshold {policy.medium_threshold}"
            )
        if secret_count > policy.secret_threshold:
            triggered_rules.append(f"secret findings {secret_count} exceed threshold {policy.secret_threshold}")
        if policy.fail_on_reachable_critical and reachable_critical > 0:
            triggered_rules.append(f"reachable critical findings detected: {reachable_critical}")
        if policy.fail_on_new_critical and new_critical > 0:
            triggered_rules.append(f"new critical findings introduced: {new_critical}")

        if triggered_rules:
            result = PolicyResult.FAIL if policy.mode == PolicyMode.BLOCKING else PolicyResult.ADVISORY
            blocking_reason = triggered_rules[0] if result == PolicyResult.FAIL else None
        else:
            result = PolicyResult.PASS
            blocking_reason = None

        return PolicyEvaluation(
            result=result,
            blocking_reason=blocking_reason,
            details={
                "triggered_rules": triggered_rules,
                "thresholds": {
                    "critical": policy.critical_threshold,
                    "high": policy.high_threshold,
                    "medium": policy.medium_threshold,
                    "secret": policy.secret_threshold,
                    "reachable_critical": policy.fail_on_reachable_critical,
                    "new_critical": policy.fail_on_new_critical,
                },
                "counts": {
                    "severity": severity_counts,
                    "secret": secret_count,
                    "reachable_critical": reachable_critical,
                    "new_critical": new_critical,
                },
            },
        )
