from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class ProjectEnvironment(StrEnum):
    PRODUCTION = "production"
    STAGING = "staging"
    DEVELOPMENT = "development"


class ProjectTier(StrEnum):
    TIER_0 = "tier-0"
    TIER_1 = "tier-1"
    TIER_2 = "tier-2"


class PolicyMode(StrEnum):
    BLOCKING = "blocking"
    ADVISORY = "advisory"


class PolicyResult(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    ADVISORY = "advisory"


class ScanStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ScanTrigger(StrEnum):
    MANUAL = "manual"
    CI = "ci"
    SCHEDULED = "scheduled"


class FindingSeverity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class FindingCategory(StrEnum):
    CODE = "code"
    DEPENDENCY = "dependency"
    CONTAINER = "container"
    SECRET = "secret"


class FindingStatus(StrEnum):
    OPEN = "open"
    IN_REVIEW = "in_review"
    RESOLVED = "resolved"
    ACCEPTED_RISK = "accepted_risk"
