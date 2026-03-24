from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import PolicyResult, ProjectEnvironment, ProjectTier, ScanStatus


class ProjectCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=3, max_length=160)
    slug: str | None = Field(default=None, min_length=3, max_length=160)
    description: str = Field(default="", max_length=2000)
    repo_url: str | None = Field(default=None, max_length=255)
    repository_path: str | None = Field(default=None, max_length=255)
    default_branch: str = Field(default="main", min_length=1, max_length=80)
    language: str = Field(default="Python", min_length=1, max_length=80)
    package_manager: str = Field(default="pip", min_length=1, max_length=80)
    image_ref: str | None = Field(default=None, max_length=255)
    owner_team: str = Field(default="Platform Security", min_length=2, max_length=120)
    environment: ProjectEnvironment = ProjectEnvironment.PRODUCTION
    tier: ProjectTier = ProjectTier.TIER_1
    tags: list[str] = Field(default_factory=list)
    policy_id: str | None = None

    @field_validator("slug")
    @classmethod
    def normalize_slug(cls, value: str | None) -> str | None:
        return value.lower() if value else value

    @field_validator("repo_url")
    @classmethod
    def validate_repo_url(cls, value: str | None) -> str | None:
        if value and not value.startswith(("http://", "https://")):
            raise ValueError("repo_url must start with http:// or https://")
        return value

    @field_validator("repo_url", "repository_path", "image_ref", "policy_id", mode="before")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, value: list[str]) -> list[str]:
        normalized: list[str] = []
        seen: set[str] = set()
        for item in value:
            cleaned = item.strip().lower().replace(" ", "-")
            if cleaned and cleaned not in seen:
                normalized.append(cleaned)
                seen.add(cleaned)
        return normalized

    @model_validator(mode="after")
    def validate_sources(self) -> "ProjectCreate":
        if not self.repo_url and not self.repository_path and not self.image_ref:
            raise ValueError("At least one repository or image source must be provided")
        return self


class ProjectRead(BaseModel):
    id: str
    name: str
    slug: str
    description: str
    repo_url: str | None
    repository_path: str | None
    default_branch: str
    language: str
    package_manager: str
    image_ref: str | None
    owner_team: str
    environment: ProjectEnvironment
    tier: ProjectTier
    tags: list[str]
    policy_id: str | None
    policy_name: str | None = None
    open_findings: int = 0
    critical_findings: int = 0
    risk_score: int = 0
    latest_scan_id: str | None = None
    latest_scan_status: ScanStatus | None = None
    latest_policy_result: PolicyResult | None = None
    latest_scan_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ProjectSummary(BaseModel):
    id: str
    name: str
    slug: str
    owner_team: str
    tier: ProjectTier
    environment: ProjectEnvironment
    risk_score: int
    open_findings: int
    critical_findings: int
    latest_policy_result: PolicyResult | None
    latest_scan_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
