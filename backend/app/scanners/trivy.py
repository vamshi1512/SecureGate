from __future__ import annotations

import json
import re
from pathlib import Path

from app.models.enums import FindingCategory, FindingSeverity
from app.scanners.base import FindingBlueprint, ScannerContext, StageResult, relative_path


DEPENDENCY_CATALOG: dict[str, list[dict[str, object]]] = {
    "django": [
        {
            "version": "2.2.0",
            "title": "Django vulnerable to CVE-2019-12308",
            "severity": FindingSeverity.HIGH,
            "cve": "CVE-2019-12308",
            "cvss": 7.5,
            "epss": 0.71,
            "fix_version": "2.2.24",
            "remediation": "Upgrade Django to a patched long-term support release.",
        }
    ],
    "requests": [
        {
            "version": "2.19.1",
            "title": "Requests dependency pinned below patched redirect handling release",
            "severity": FindingSeverity.MEDIUM,
            "cve": "CVE-2023-32681",
            "cvss": 5.3,
            "epss": 0.26,
            "fix_version": "2.31.0",
            "remediation": "Upgrade requests to the current stable branch and regenerate the lockfile.",
        }
    ],
    "pyyaml": [
        {
            "version": "5.3.1",
            "title": "PyYAML dependency allows unsafe loader abuse",
            "severity": FindingSeverity.MEDIUM,
            "cve": "CVE-2020-14343",
            "cvss": 5.6,
            "epss": 0.17,
            "fix_version": "6.0.2",
            "remediation": "Upgrade PyYAML and replace unsafe loader usage in application code.",
        }
    ],
    "github.com/dgrijalva/jwt-go": [
        {
            "version": "v3.2.0+incompatible",
            "title": "jwt-go vulnerable to algorithm confusion attacks",
            "severity": FindingSeverity.CRITICAL,
            "cve": "CVE-2020-26160",
            "cvss": 9.8,
            "epss": 0.92,
            "fix_version": "github.com/golang-jwt/jwt/v5",
            "remediation": "Migrate to maintained golang-jwt module and update token validation logic.",
        }
    ],
    "jinja2": [
        {
            "version": "2.10.1",
            "title": "Jinja2 contains sandbox escape issues",
            "severity": FindingSeverity.HIGH,
            "cve": "CVE-2019-10906",
            "cvss": 7.8,
            "epss": 0.43,
            "fix_version": "2.11.3",
            "remediation": "Upgrade Jinja2 and rebuild transitive artifacts.",
        }
    ],
    "urllib3": [
        {
            "version": "1.25.3",
            "title": "urllib3 pinned to release with CRLF injection issue",
            "severity": FindingSeverity.MEDIUM,
            "cve": "CVE-2019-11236",
            "cvss": 6.1,
            "epss": 0.19,
            "fix_version": "1.26.18",
            "remediation": "Upgrade urllib3 to the patched branch.",
        }
    ],
    "lodash": [
        {
            "version": "4.17.15",
            "title": "Lodash vulnerable to command injection and prototype pollution",
            "severity": FindingSeverity.HIGH,
            "cve": "CVE-2021-23337",
            "cvss": 7.2,
            "epss": 0.81,
            "fix_version": "4.17.21",
            "remediation": "Upgrade lodash and regenerate the lockfile to remove the vulnerable tree.",
        }
    ],
    "minimist": [
        {
            "version": "0.0.8",
            "title": "Minimist prototype pollution vulnerability",
            "severity": FindingSeverity.CRITICAL,
            "cve": "CVE-2020-7598",
            "cvss": 9.8,
            "epss": 0.95,
            "fix_version": "1.2.8",
            "remediation": "Upgrade minimist and review argument parsing for untrusted input.",
        }
    ],
}


BASE_IMAGE_CATALOG: dict[str, dict[str, object]] = {
    "python:3.10-alpine": {
        "title": "Base image pinned below current patch line",
        "severity": FindingSeverity.HIGH,
        "cve": "CVE-2024-24576",
        "cvss": 8.1,
        "epss": 0.44,
        "fix_version": "python:3.12-alpine",
        "remediation": "Rebase the image to a currently supported Python runtime and rebuild artifacts.",
    },
    "golang:1.19-alpine": {
        "title": "Go runtime image carries outdated libc packages",
        "severity": FindingSeverity.HIGH,
        "cve": "CVE-2023-4911",
        "cvss": 7.8,
        "epss": 0.67,
        "fix_version": "golang:1.22-alpine",
        "remediation": "Upgrade the builder image and rebuild downstream containers.",
    },
    "node:16-alpine": {
        "title": "Node 16 image is out of support",
        "severity": FindingSeverity.CRITICAL,
        "cve": "CVE-2024-27983",
        "cvss": 9.1,
        "epss": 0.74,
        "fix_version": "node:20-alpine",
        "remediation": "Move to a supported Node LTS image and refresh dependencies.",
    },
}


class TrivyDependencyScanner:
    key = "dependency"
    label = "Dependency Scan"
    scanner_name = "trivy-fs-sim"

    async def run(self, context: ScannerContext) -> StageResult:
        repo_path = context.repo_path
        if not repo_path or not repo_path.exists():
            return StageResult(key=self.key, label=self.label, detail="Repository path unavailable", status="skipped")

        findings: list[FindingBlueprint] = []
        findings.extend(self._from_requirements(repo_path))
        findings.extend(self._from_package_json(repo_path))
        findings.extend(self._from_go_mod(repo_path))

        return StageResult(
            key=self.key,
            label=self.label,
            findings=findings,
            detail="Dependency inventory analyzed with Trivy-compatible vulnerability mappings",
        )

    def _from_requirements(self, repo_path: Path) -> list[FindingBlueprint]:
        findings: list[FindingBlueprint] = []
        req_path = repo_path / "requirements.txt"
        if not req_path.exists():
            return findings
        for line in req_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            raw = line.strip()
            if not raw or raw.startswith("#") or "==" not in raw:
                continue
            package, version = raw.split("==", 1)
            findings.extend(self._catalog_findings(package, version, relative_path(repo_path, req_path)))
        return findings

    def _from_package_json(self, repo_path: Path) -> list[FindingBlueprint]:
        package_json = repo_path / "package.json"
        if not package_json.exists():
            return []
        payload = json.loads(package_json.read_text(encoding="utf-8", errors="ignore"))
        findings: list[FindingBlueprint] = []
        for section in ("dependencies", "devDependencies"):
            for package, version in (payload.get(section) or {}).items():
                findings.extend(
                    self._catalog_findings(package, str(version).lstrip("^~"), relative_path(repo_path, package_json))
                )
        return findings

    def _from_go_mod(self, repo_path: Path) -> list[FindingBlueprint]:
        go_mod = repo_path / "go.mod"
        if not go_mod.exists():
            return []
        findings: list[FindingBlueprint] = []
        for match in re.finditer(r"^\s*([^\s]+)\s+(v[^\s]+)$", go_mod.read_text(encoding="utf-8", errors="ignore"), re.MULTILINE):
            package, version = match.groups()
            findings.extend(self._catalog_findings(package, version, relative_path(repo_path, go_mod)))
        return findings

    def _catalog_findings(self, package: str, version: str, manifest: str) -> list[FindingBlueprint]:
        entries = DEPENDENCY_CATALOG.get(package.lower()) or DEPENDENCY_CATALOG.get(package)
        if not entries:
            return []
        findings: list[FindingBlueprint] = []
        for entry in entries:
            if entry["version"] != version:
                continue
            findings.append(
                FindingBlueprint(
                    title=str(entry["title"]),
                    description=f"{package} {version} matched the SecureGate dependency advisory catalog.",
                    severity=entry["severity"],
                    category=FindingCategory.DEPENDENCY,
                    scanner=self.scanner_name,
                    remediation=str(entry["remediation"]),
                    file_path=manifest,
                    package_name=package,
                    package_version=version,
                    fix_version=str(entry["fix_version"]),
                    cve=str(entry["cve"]),
                    cvss_score=float(entry["cvss"]),
                    epss_score=float(entry["epss"]),
                    evidence=f"{package} {version}",
                )
            )
        return findings


class TrivyImageScanner:
    key = "container"
    label = "Container Scan"
    scanner_name = "trivy-image-sim"

    async def run(self, context: ScannerContext) -> StageResult:
        repo_path = context.repo_path
        findings: list[FindingBlueprint] = []
        dockerfile = repo_path / "Dockerfile" if repo_path else None
        docker_text = dockerfile.read_text(encoding="utf-8", errors="ignore") if dockerfile and dockerfile.exists() else ""
        findings.extend(self._base_image_findings(repo_path, docker_text))
        findings.extend(self._misconfig_findings(repo_path, docker_text))
        return StageResult(
            key=self.key,
            label=self.label,
            findings=findings,
            detail="Container image configuration and base image posture analyzed with Trivy-compatible checks",
        )

    def _base_image_findings(self, repo_path: Path | None, docker_text: str) -> list[FindingBlueprint]:
        findings: list[FindingBlueprint] = []
        for image, entry in BASE_IMAGE_CATALOG.items():
            if f"FROM {image}" not in docker_text:
                continue
            findings.append(
                FindingBlueprint(
                    title=str(entry["title"]),
                    description=f"Base image {image} matched the SecureGate image advisory catalog.",
                    severity=entry["severity"],
                    category=FindingCategory.CONTAINER,
                    scanner=self.scanner_name,
                    remediation=str(entry["remediation"]),
                    file_path="Dockerfile" if repo_path else None,
                    package_name=image,
                    package_version=image,
                    fix_version=str(entry["fix_version"]),
                    cve=str(entry["cve"]),
                    cvss_score=float(entry["cvss"]),
                    epss_score=float(entry["epss"]),
                    evidence=image,
                )
            )
        return findings

    def _misconfig_findings(self, repo_path: Path | None, docker_text: str) -> list[FindingBlueprint]:
        findings: list[FindingBlueprint] = []
        if "USER " not in docker_text:
            findings.append(
                FindingBlueprint(
                    title="Container runs as root by default",
                    description="Dockerfile does not switch to a non-root user before runtime.",
                    severity=FindingSeverity.MEDIUM,
                    category=FindingCategory.CONTAINER,
                    scanner=self.scanner_name,
                    remediation="Add a dedicated non-root runtime user and switch to it before ENTRYPOINT.",
                    file_path="Dockerfile" if repo_path else None,
                    evidence="No USER instruction detected",
                )
            )
        if re.search(r"(curl|wget).+\|\s*sh", docker_text):
            findings.append(
                FindingBlueprint(
                    title="Remote shell bootstrap in Dockerfile",
                    description="Build pipeline downloads and executes a remote shell script during image creation.",
                    severity=FindingSeverity.HIGH,
                    category=FindingCategory.CONTAINER,
                    scanner=self.scanner_name,
                    remediation="Pin artifacts by digest or package manager signatures instead of piping into a shell.",
                    file_path="Dockerfile" if repo_path else None,
                    evidence="Remote script executed through shell pipe",
                )
            )
        if "ADD https://" in docker_text:
            findings.append(
                FindingBlueprint(
                    title="Dockerfile fetches remote artifact with ADD",
                    description="Remote artifact retrieval in Dockerfile weakens supply chain traceability.",
                    severity=FindingSeverity.MEDIUM,
                    category=FindingCategory.CONTAINER,
                    scanner=self.scanner_name,
                    remediation="Fetch artifacts in CI, verify checksums, and COPY pinned assets into the image.",
                    file_path="Dockerfile" if repo_path else None,
                    evidence="ADD https:// detected",
                )
            )
        return findings
