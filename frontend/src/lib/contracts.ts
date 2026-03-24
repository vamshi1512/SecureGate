import { z } from "zod";


export const projectEnvironmentOptions = ["production", "staging", "development"] as const;
export const projectTierOptions = ["tier-0", "tier-1", "tier-2"] as const;
export const policyModeOptions = ["blocking", "advisory"] as const;
export const scanTriggerOptions = ["manual", "ci", "scheduled"] as const;
export const scannerProfileOptions = ["full", "quick", "delta"] as const;
export const findingStatusOptions = ["open", "in_review", "resolved", "accepted_risk"] as const;
export const findingSeverityOptions = ["critical", "high", "medium", "low", "info"] as const;
export const findingCategoryOptions = ["code", "dependency", "container", "secret"] as const;

export const projectCreateSchema = z
  .object({
    name: z.string().trim().min(3).max(160),
    description: z.string().trim().max(2000).default(""),
    repo_url: z.string().trim().url().max(255).optional(),
    repository_path: z.string().trim().max(255).optional(),
    default_branch: z.string().trim().min(1).max(80).default("main"),
    language: z.string().trim().min(1).max(80),
    package_manager: z.string().trim().min(1).max(80),
    image_ref: z.string().trim().max(255).optional(),
    owner_team: z.string().trim().min(2).max(120),
    environment: z.enum(projectEnvironmentOptions),
    tier: z.enum(projectTierOptions),
    tags: z.array(z.string().trim().min(1).max(40)).default([]),
    policy_id: z.string().trim().min(1).optional(),
  })
  .superRefine((value, context) => {
    if (!value.repo_url && !value.repository_path && !value.image_ref) {
      context.addIssue({
        code: z.ZodIssueCode.custom,
        message: "Provide at least a repository URL, repository path, or image reference.",
        path: ["repo_url"],
      });
    }
  });

export const policyCreateSchema = z.object({
  name: z.string().trim().min(3).max(160),
  description: z.string().trim().max(2000).default(""),
  mode: z.enum(policyModeOptions),
  critical_threshold: z.number().int().min(0),
  high_threshold: z.number().int().min(0),
  medium_threshold: z.number().int().min(0),
  secret_threshold: z.number().int().min(0),
  fail_on_reachable_critical: z.boolean(),
  fail_on_new_critical: z.boolean(),
  is_active: z.boolean().default(true),
});

export const findingUpdateSchema = z
  .object({
    status: z.enum(findingStatusOptions).optional(),
    owner_id: z.string().trim().min(1).optional(),
    remediation_notes: z.string().max(4000).optional(),
    accepted_reason: z.string().trim().min(1).max(2000).optional(),
  })
  .superRefine((value, context) => {
    if (value.status === "accepted_risk" && !value.accepted_reason) {
      context.addIssue({
        code: z.ZodIssueCode.custom,
        message: "Accepted risk findings require a reason.",
        path: ["accepted_reason"],
      });
    }
  });

export const scanCreateSchema = z.object({
  project_id: z.string().trim().min(1),
  trigger: z.enum(scanTriggerOptions),
  git_ref: z.string().trim().min(1).max(120),
  commit_sha: z.string().trim().max(64).optional(),
  scanner_profile: z.enum(scannerProfileOptions),
});

export const pipelineSimulationSchema = z.object({
  project_id: z.string().trim().min(1),
  branch: z.string().trim().min(1).max(120),
  commit_sha: z.string().trim().max(64).optional(),
});

export type ProjectCreateInput = z.infer<typeof projectCreateSchema>;
export type PolicyCreateInput = z.infer<typeof policyCreateSchema>;
export type FindingUpdateInput = z.infer<typeof findingUpdateSchema>;
export type ScanCreateInput = z.infer<typeof scanCreateSchema>;
export type PipelineSimulationInput = z.infer<typeof pipelineSimulationSchema>;

export function normalizeOptionalText(value: string): string | undefined {
  const trimmed = value.trim();
  return trimmed ? trimmed : undefined;
}

export function parseTagInput(value: string): string[] {
  return value
    .split(",")
    .map((item) => item.trim().toLowerCase().replaceAll(" ", "-"))
    .filter(Boolean);
}

export function firstIssueMessage(error: z.ZodError): string {
  return error.issues[0]?.message ?? "Validation failed.";
}
