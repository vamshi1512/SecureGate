from __future__ import annotations

from app.scanners.base import ScannerContext, StageResult
from app.scanners.secrets import SecretScanner
from app.scanners.semgrep import SemgrepScanner
from app.scanners.trivy import TrivyDependencyScanner, TrivyImageScanner


class ScanOrchestrator:
    def __init__(self) -> None:
        self.scanners = [
            SemgrepScanner(),
            TrivyDependencyScanner(),
            TrivyImageScanner(),
            SecretScanner(),
        ]

    async def run(self, context: ScannerContext) -> list[StageResult]:
        stages: list[StageResult] = []
        for scanner in self.scanners:
            stages.append(await scanner.run(context))
        return stages
