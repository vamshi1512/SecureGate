from __future__ import annotations

import re

from app.models.enums import FindingCategory, FindingSeverity
from app.scanners.base import FindingBlueprint, ScannerContext, StageResult, line_number, relative_path, walk_source_files


SECRET_PATTERNS = [
    (
        "aws-secret",
        re.compile(r"AWS_SECRET_ACCESS_KEY\s*=\s*[A-Za-z0-9/+=]{20,}", re.MULTILINE),
        "AWS secret key committed to repository",
        FindingSeverity.CRITICAL,
        "Remove the secret from source, rotate the credential, and source it from a secret manager.",
    ),
    (
        "github-token",
        re.compile(r"ghp_[A-Za-z0-9]{20,}", re.MULTILINE),
        "GitHub personal access token exposed in plaintext",
        FindingSeverity.CRITICAL,
        "Revoke the token, replace it with an app or workload identity, and purge it from history.",
    ),
    (
        "private-key",
        re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----", re.MULTILINE),
        "Private key material present in repository",
        FindingSeverity.CRITICAL,
        "Rotate the keypair and move the private key to managed secret storage.",
    ),
    (
        "database-url",
        re.compile(r"DATABASE_URL\s*=\s*[^\n]+:[^\n]+@[^\n]+", re.MULTILINE),
        "Database credential embedded in environment file",
        FindingSeverity.HIGH,
        "Store database credentials in a vault-backed environment injection path.",
    ),
]


class SecretScanner:
    key = "secret"
    label = "Secret Scan"
    scanner_name = "secret-sim"

    async def run(self, context: ScannerContext) -> StageResult:
        repo_path = context.repo_path
        if not repo_path or not repo_path.exists():
            return StageResult(key=self.key, label=self.label, detail="Repository path unavailable", status="skipped")

        findings: list[FindingBlueprint] = []
        seen: set[str] = set()
        for path in walk_source_files(repo_path):
            content = path.read_text(encoding="utf-8", errors="ignore")
            for rule_id, pattern, title, severity, remediation in SECRET_PATTERNS:
                for match in pattern.finditer(content):
                    finding = FindingBlueprint(
                        title=title,
                        description="A high-confidence secret pattern was detected in repository content.",
                        severity=severity,
                        category=FindingCategory.SECRET,
                        scanner=self.scanner_name,
                        remediation=remediation,
                        rule_id=rule_id,
                        file_path=relative_path(repo_path, path),
                        line_start=line_number(content, match.start()),
                        line_end=line_number(content, match.end()),
                        evidence=match.group(0).strip()[:240],
                        is_reachable=True,
                    )
                    if finding.fingerprint in seen:
                        continue
                    seen.add(finding.fingerprint)
                    findings.append(finding)

        return StageResult(
            key=self.key,
            label=self.label,
            findings=findings,
            detail="High-confidence secret patterns and credential disclosures detected in repository content",
        )
