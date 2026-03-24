from __future__ import annotations

import re
from dataclasses import dataclass

from app.models.enums import FindingCategory, FindingSeverity
from app.scanners.base import FindingBlueprint, ScannerContext, StageResult, line_number, relative_path, walk_source_files


@dataclass(frozen=True, slots=True)
class CodeRule:
    rule_id: str
    title: str
    pattern: re.Pattern[str]
    severity: FindingSeverity
    description: str
    remediation: str


CODE_RULES = [
    CodeRule(
        rule_id="python.command-injection",
        title="Shell command constructed from untrusted input",
        pattern=re.compile(r"subprocess\.run\(.+shell\s*=\s*True", re.MULTILINE),
        severity=FindingSeverity.CRITICAL,
        description="Command execution reaches a shell with attacker-controlled input.",
        remediation="Remove shell invocation and pass explicit argument arrays with strict allowlists.",
    ),
    CodeRule(
        rule_id="python.unsafe-yaml-load",
        title="Unsafe YAML loader can instantiate arbitrary objects",
        pattern=re.compile(r"yaml\.load\(", re.MULTILINE),
        severity=FindingSeverity.HIGH,
        description="Unsafe YAML deserialization can lead to remote code execution on crafted payloads.",
        remediation="Use yaml.safe_load and reject custom object construction.",
    ),
    CodeRule(
        rule_id="python.jwt-verification-disabled",
        title="JWT signature verification disabled",
        pattern=re.compile(r"verify_signature\"\s*:\s*False", re.MULTILINE),
        severity=FindingSeverity.CRITICAL,
        description="Tokens are decoded without verifying their cryptographic signature.",
        remediation="Require signature validation and pin issuer and audience checks.",
    ),
    CodeRule(
        rule_id="go.shell-exec",
        title="Go service executes shell through sh -c",
        pattern=re.compile(r"exec\.Command\(\"/bin/sh\",\s*\"-c\"", re.MULTILINE),
        severity=FindingSeverity.HIGH,
        description="Shell execution in service code can expose a command injection path.",
        remediation="Replace shell execution with direct command arguments and strict validation.",
    ),
    CodeRule(
        rule_id="python.eval",
        title="Dynamic code execution via eval",
        pattern=re.compile(r"\beval\(", re.MULTILINE),
        severity=FindingSeverity.HIGH,
        description="Dynamic evaluation of strings allows arbitrary code execution if the input is attacker influenced.",
        remediation="Replace eval with explicit parsing or safe interpreters.",
    ),
    CodeRule(
        rule_id="python.unsafe-pickle",
        title="Unsafe pickle loading",
        pattern=re.compile(r"pickle\.loads\(", re.MULTILINE),
        severity=FindingSeverity.HIGH,
        description="Pickle deserialization is unsafe with untrusted data and can execute arbitrary code.",
        remediation="Use signed structured data formats such as JSON or restrict the source and signature of payloads.",
    ),
    CodeRule(
        rule_id="frontend.dom-xss",
        title="Dynamic HTML rendering without sanitization",
        pattern=re.compile(r"dangerouslySetInnerHTML|innerHTML\s*=", re.MULTILINE),
        severity=FindingSeverity.MEDIUM,
        description="Unsanitized HTML rendering risks DOM-based cross-site scripting.",
        remediation="Sanitize content before rendering or render as plain text.",
    ),
    CodeRule(
        rule_id="frontend.eval",
        title="JavaScript eval detected",
        pattern=re.compile(r"\beval\(", re.MULTILINE),
        severity=FindingSeverity.HIGH,
        description="The use of eval creates an arbitrary code execution sink in the client or server runtime.",
        remediation="Replace eval with a typed parser or a constrained expression engine.",
    ),
]


class SemgrepScanner:
    key = "code"
    label = "Code Scan"
    scanner_name = "semgrep-sim"

    async def run(self, context: ScannerContext) -> StageResult:
        repo_path = context.repo_path
        if not repo_path or not repo_path.exists():
            return StageResult(key=self.key, label=self.label, detail="Repository path unavailable", status="skipped")

        findings: list[FindingBlueprint] = []
        fingerprints: set[str] = set()
        for path in walk_source_files(repo_path):
            if path.suffix.lower() not in {".py", ".go", ".js", ".jsx", ".ts", ".tsx", ".yaml", ".yml"}:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
            for rule in CODE_RULES:
                for match in rule.pattern.finditer(content):
                    finding = FindingBlueprint(
                        title=rule.title,
                        description=rule.description,
                        severity=rule.severity,
                        category=FindingCategory.CODE,
                        scanner=self.scanner_name,
                        remediation=rule.remediation,
                        rule_id=rule.rule_id,
                        file_path=relative_path(repo_path, path),
                        line_start=line_number(content, match.start()),
                        line_end=line_number(content, match.end()),
                        evidence=match.group(0).strip()[:240],
                        is_reachable=rule.severity in {FindingSeverity.CRITICAL, FindingSeverity.HIGH},
                    )
                    if finding.fingerprint in fingerprints:
                        continue
                    fingerprints.add(finding.fingerprint)
                    findings.append(finding)

        detail = "Static code analysis via Semgrep-compatible rules"
        return StageResult(key=self.key, label=self.label, findings=findings, detail=detail)
