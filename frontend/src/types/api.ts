export type UserRole = "admin" | "analyst" | "viewer";
export type ProjectEnvironment = "production" | "staging" | "development";
export type ProjectTier = "tier-0" | "tier-1" | "tier-2";
export type PolicyMode = "blocking" | "advisory";
export type PolicyResult = "pass" | "fail" | "advisory";
export type ScanStatus = "queued" | "running" | "completed" | "failed";
export type ScanTrigger = "manual" | "ci" | "scheduled";
export type StageStatus = "queued" | "running" | "completed" | "passed" | "blocked" | "failed";
export type FindingSeverity = "critical" | "high" | "medium" | "low" | "info";
export type FindingCategory = "code" | "dependency" | "container" | "secret";
export type FindingStatus = "open" | "in_review" | "resolved" | "accepted_risk";
export type AuditEntityType = "project" | "scan" | "finding" | "policy" | "user";

export interface ListResponse<T> {
  items: T[];
  total: number;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  team: string;
  is_active: boolean;
}

export interface AuthSession {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Project {
  id: string;
  name: string;
  slug: string;
  description: string;
  repo_url: string | null;
  repository_path: string | null;
  default_branch: string;
  language: string;
  package_manager: string;
  image_ref: string | null;
  owner_team: string;
  environment: ProjectEnvironment;
  tier: ProjectTier;
  tags: string[];
  policy_id: string | null;
  policy_name: string | null;
  open_findings: number;
  critical_findings: number;
  risk_score: number;
  latest_scan_id: string | null;
  latest_scan_status: ScanStatus | null;
  latest_policy_result: PolicyResult | null;
  latest_scan_at: string | null;
}

export interface Policy {
  id: string;
  name: string;
  description: string;
  mode: PolicyMode;
  critical_threshold: number;
  high_threshold: number;
  medium_threshold: number;
  secret_threshold: number;
  fail_on_reachable_critical: boolean;
  fail_on_new_critical: boolean;
  is_active: boolean;
  created_at: string;
}

export interface StageSummary {
  key: string;
  label: string;
  finding_count: number;
  detail: string;
  status: StageStatus;
}

export interface SeveritySummary {
  critical: number;
  high: number;
  medium: number;
  low: number;
  info: number;
}

export interface CategorySummary {
  code: number;
  dependency: number;
  container: number;
  secret: number;
}

export interface StatusSummary {
  open: number;
  in_review: number;
  resolved: number;
  accepted_risk: number;
}

export interface ScanSummary {
  total_findings: number;
  severity: SeveritySummary;
  category: CategorySummary;
  status: StatusSummary;
  risk_score: number;
}

export interface Scan {
  id: string;
  project_id: string;
  project_name: string;
  status: ScanStatus;
  trigger: ScanTrigger;
  git_ref: string;
  commit_sha: string | null;
  scanner_profile: string;
  queued_at: string;
  started_at: string | null;
  completed_at: string | null;
  duration_seconds: number | null;
  policy_result: PolicyResult | null;
  blocking_reason: string | null;
  summary: ScanSummary;
  stage_summaries: StageSummary[];
}

export interface ScanComparisonItem {
  fingerprint: string;
  title: string;
  severity: FindingSeverity;
  category: FindingCategory;
  project_name: string;
}

export interface ScanComparison {
  scan_id: string;
  baseline_id: string | null;
  new_count: number;
  resolved_count: number;
  persistent_count: number;
  new_findings: ScanComparisonItem[];
  resolved_findings: ScanComparisonItem[];
}

export interface Finding {
  id: string;
  project_id: string;
  scan_run_id: string;
  project_name: string;
  fingerprint: string;
  title: string;
  description: string;
  severity: FindingSeverity;
  category: FindingCategory;
  scanner: string;
  rule_id: string | null;
  status: FindingStatus;
  file_path: string | null;
  line_start: number | null;
  line_end: number | null;
  package_name: string | null;
  package_version: string | null;
  fix_version: string | null;
  cve: string | null;
  cvss_score: number | null;
  epss_score: number | null;
  is_reachable: boolean;
  remediation: string;
  remediation_notes: string;
  accepted_reason: string | null;
  evidence: string | null;
  first_seen_at: string;
  last_seen_at: string;
  owner: User | null;
}

export interface MetricCard {
  label: string;
  value: string;
  delta: string;
  tone: string;
  hint: string;
}

export interface SeverityBucket {
  severity: FindingSeverity;
  count: number;
}

export interface CategoryBucket {
  category: FindingCategory;
  count: number;
}

export interface TrendPoint {
  timestamp: string;
  critical: number;
  high: number;
  medium: number;
  low: number;
}

export interface VulnerableProject {
  id: string;
  name: string;
  owner_team: string;
  tier: ProjectTier;
  risk_score: number;
  open_findings: number;
  critical_findings: number;
  policy_result: PolicyResult | null;
  latest_scan_at: string | null;
}

export interface ComplianceBucket {
  label: string;
  count: number;
}

export interface RecentScan {
  id: string;
  project_name: string;
  trigger: ScanTrigger;
  policy_result: PolicyResult | null;
  status: ScanStatus;
  queued_at: string;
  summary: Scan["summary"];
}

export interface DashboardOverview {
  metrics: MetricCard[];
  severity_breakdown: SeverityBucket[];
  category_breakdown: CategoryBucket[];
  trend: TrendPoint[];
  vulnerable_projects: VulnerableProject[];
  compliance_summary: ComplianceBucket[];
  recent_scans: RecentScan[];
}

export interface AuditEntry {
  id: string;
  actor_id: string | null;
  actor_email: string | null;
  action: string;
  entity_type: AuditEntityType | string;
  entity_id: string;
  message: string;
  details: Record<string, string>;
  created_at: string;
}

export interface PipelineStage {
  name: string;
  status: StageStatus | string;
  detail: string;
  finding_count: number;
}

export interface PipelineSimulation {
  project_name: string;
  scan_id: string;
  blocked: boolean;
  policy_result: PolicyResult | "pending";
  summary: ScanSummary;
  blocking_reason: string | null;
  stages: PipelineStage[];
}
