from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha1
from pathlib import Path
from typing import Protocol

from app.models.enums import FindingCategory, FindingSeverity


BACKEND_ROOT = Path(__file__).resolve().parents[2]
IGNORED_DIRS = {".git", ".venv", "node_modules", "dist", "__pycache__"}


class ScanProject(Protocol):
    repository_path: str | None


@dataclass(slots=True)
class ScannerContext:
    project: ScanProject
    git_ref: str
    commit_sha: str | None
    image_ref: str | None
    scan_cli_enabled: bool = False

    @property
    def repo_path(self) -> Path | None:
        if not self.project.repository_path:
            return None
        candidate = Path(self.project.repository_path)
        return candidate if candidate.is_absolute() else BACKEND_ROOT / candidate


@dataclass(slots=True)
class FindingBlueprint:
    title: str
    description: str
    severity: FindingSeverity
    category: FindingCategory
    scanner: str
    remediation: str
    rule_id: str | None = None
    file_path: str | None = None
    line_start: int | None = None
    line_end: int | None = None
    package_name: str | None = None
    package_version: str | None = None
    fix_version: str | None = None
    cve: str | None = None
    cvss_score: float | None = None
    epss_score: float | None = None
    is_reachable: bool = False
    evidence: str | None = None

    @property
    def fingerprint(self) -> str:
        raw = "|".join(
            str(part or "")
            for part in (
                self.category,
                self.scanner,
                self.rule_id,
                self.title,
                self.file_path,
                self.package_name,
                self.package_version,
                self.cve,
            )
        )
        return sha1(raw.encode("utf-8")).hexdigest()


@dataclass(slots=True)
class StageResult:
    key: str
    label: str
    findings: list[FindingBlueprint] = field(default_factory=list)
    detail: str = ""
    status: str = "completed"

    def to_summary(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "label": self.label,
            "finding_count": len(self.findings),
            "detail": self.detail or f"{len(self.findings)} findings",
            "status": self.status,
        }


def walk_source_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if path.is_file():
            files.append(path)
    return files


def relative_path(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def line_number(content: str, offset: int) -> int:
    return content[:offset].count("\n") + 1
