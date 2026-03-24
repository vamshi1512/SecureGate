import { useState } from "react";
import { GitBranch, Package2, Play, Plus, ShieldCheck } from "lucide-react";

import { EmptyState, ErrorState, LoadingState } from "@/components/data-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusPill } from "@/components/status-pill";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import {
  useCreateProjectMutation,
  usePoliciesQuery,
  useProjectsQuery,
  useTriggerScanMutation,
} from "@/hooks/use-securegate";
import {
  firstIssueMessage,
  normalizeOptionalText,
  parseTagInput,
  projectCreateSchema,
  projectEnvironmentOptions,
  projectTierOptions,
} from "@/lib/contracts";
import { getErrorMessage } from "@/lib/api";
import { formatRelative } from "@/lib/format";

function createInitialForm() {
  return {
    name: "",
    description: "",
    repo_url: "",
    repository_path: "",
    image_ref: "",
    default_branch: "main",
    language: "Python",
    package_manager: "pip",
    owner_team: "Platform Security",
    environment: "production",
    tier: "tier-1",
    tags: "",
    policy_id: "",
  };
}

export function ProjectsPage() {
  const projectsQuery = useProjectsQuery();
  const policiesQuery = usePoliciesQuery();
  const projects = projectsQuery.data ?? [];
  const policies = policiesQuery.data ?? [];
  const createProject = useCreateProjectMutation();
  const triggerScan = useTriggerScanMutation();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState(createInitialForm());
  const [formError, setFormError] = useState<string | null>(null);
  const selectedPolicyId = form.policy_id || policies[0]?.id || "";

  async function submit() {
    setFormError(null);
    const parsed = projectCreateSchema.safeParse({
      ...form,
      repo_url: normalizeOptionalText(form.repo_url),
      repository_path: normalizeOptionalText(form.repository_path),
      image_ref: normalizeOptionalText(form.image_ref),
      policy_id: normalizeOptionalText(selectedPolicyId),
      tags: parseTagInput(form.tags),
    });
    if (!parsed.success) {
      setFormError(firstIssueMessage(parsed.error));
      return;
    }
    await createProject.mutateAsync(parsed.data);
    setForm(createInitialForm());
    setOpen(false);
  }

  const pageError = projectsQuery.error ?? policiesQuery.error;

  return (
    <>
      <PageHeader
        eyebrow="Project Registry"
        title="Onboard repositories, define ownership, and trigger fresh scans."
        description="Each project combines repository metadata, container image context, policy selection, and the latest scan posture so security review stays tied to actual delivery assets."
        actions={
          <Dialog
            open={open}
            onOpenChange={(nextOpen) => {
              setOpen(nextOpen);
              if (!nextOpen) {
                setForm(createInitialForm());
                setFormError(null);
              }
            }}
          >
            <DialogTrigger asChild>
              <Button>
                <Plus className="h-4 w-4" />
                Add Project
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Register Project</DialogTitle>
                <DialogDescription>Capture repository, image, and policy metadata for a new SecureGate asset.</DialogDescription>
              </DialogHeader>
              <div className="grid gap-4 px-6 py-5">
                {formError ? (
                  <div className="rounded-2xl border border-amber-500/25 bg-amber-500/10 px-4 py-3 text-sm text-amber-700 dark:text-amber-200">
                    {formError}
                  </div>
                ) : null}
                {createProject.error ? (
                  <div className="rounded-2xl border border-rose-500/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-700 dark:text-rose-200">
                    {getErrorMessage(createProject.error)}
                  </div>
                ) : null}
                <Input placeholder="Project name" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
                <Textarea
                  placeholder="Description"
                  value={form.description}
                  onChange={(event) => setForm({ ...form, description: event.target.value })}
                />
                <Input placeholder="Repository URL" value={form.repo_url} onChange={(event) => setForm({ ...form, repo_url: event.target.value })} />
                <Input
                  placeholder="Repository path (optional local/demo path)"
                  value={form.repository_path}
                  onChange={(event) => setForm({ ...form, repository_path: event.target.value })}
                />
                <Input placeholder="Image reference" value={form.image_ref} onChange={(event) => setForm({ ...form, image_ref: event.target.value })} />
                <Input
                  placeholder="Default branch"
                  value={form.default_branch}
                  onChange={(event) => setForm({ ...form, default_branch: event.target.value })}
                />
                <div className="grid gap-4 md:grid-cols-2">
                  <LabeledSelect
                    label="Language"
                    value={form.language}
                    onChange={(value) => setForm({ ...form, language: value })}
                    options={["Python", "Go", "TypeScript", "Java"]}
                  />
                  <LabeledSelect
                    label="Package manager"
                    value={form.package_manager}
                    onChange={(value) => setForm({ ...form, package_manager: value })}
                    options={["pip", "go modules", "npm", "maven"]}
                  />
                  <LabeledSelect
                    label="Environment"
                    value={form.environment}
                    onChange={(value) => setForm({ ...form, environment: value })}
                    options={[...projectEnvironmentOptions]}
                  />
                  <LabeledSelect
                    label="Tier"
                    value={form.tier}
                    onChange={(value) => setForm({ ...form, tier: value })}
                    options={[...projectTierOptions]}
                  />
                </div>
                <Input placeholder="Owner team" value={form.owner_team} onChange={(event) => setForm({ ...form, owner_team: event.target.value })} />
                <Input
                  placeholder="Tags (comma separated)"
                  value={form.tags}
                  onChange={(event) => setForm({ ...form, tags: event.target.value })}
                />
                <LabeledSelect
                  label="Policy"
                  value={selectedPolicyId}
                  onChange={(value) => setForm({ ...form, policy_id: value })}
                  options={policies.map((policy) => policy.id)}
                  labels={Object.fromEntries(policies.map((policy) => [policy.id, policy.name]))}
                />
                <Button onClick={submit} disabled={createProject.isPending}>
                  {createProject.isPending ? "Saving..." : "Register project"}
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        }
      />

      {pageError ? (
        <ErrorState
          error={pageError}
          title="Project registry is unavailable"
          description="SecureGate could not load project inventory or policy assignments."
          onRetry={() => {
            void projectsQuery.refetch();
            void policiesQuery.refetch();
          }}
        />
      ) : null}

      {projectsQuery.isLoading ? (
        <LoadingState
          title="Loading registered projects"
          description="Fetching repository ownership, policies, and latest scan posture."
        />
      ) : null}

      {!projectsQuery.isLoading && !pageError && projects.length === 0 ? (
        <EmptyState
          title="No projects registered yet"
          description="Onboard a repository or container image to start building a realistic posture history and remediation workflow."
          action={
            <Button onClick={() => setOpen(true)}>
              <Plus className="h-4 w-4" />
              Add first project
            </Button>
          }
        />
      ) : null}

      {!projectsQuery.isLoading && !pageError && projects.length > 0 ? (
        <div className="grid gap-4 xl:grid-cols-2">
          {projects.map((project) => (
            <Panel
              key={project.id}
              title={project.name}
              description={project.description}
              action={
                <Button
                  variant="outline"
                  onClick={() =>
                    triggerScan.mutate({
                      project_id: project.id,
                      trigger: "manual",
                      git_ref: project.default_branch,
                      scanner_profile: "full",
                    })
                  }
                  disabled={triggerScan.isPending}
                >
                  <Play className="h-4 w-4" />
                  Run scan
                </Button>
              }
            >
              <div className="grid gap-5">
                <div className="flex flex-wrap gap-2">
                  <StatusPill value={project.environment} />
                  <StatusPill value={project.tier} />
                  <StatusPill value={project.latest_policy_result ?? project.latest_scan_status} />
                  {project.tags.map((tag) => (
                    <span key={tag} className="rounded-full border border-border/70 px-3 py-1 text-xs text-muted-foreground">
                      {tag}
                    </span>
                  ))}
                </div>

                <div className="grid gap-4 md:grid-cols-3">
                  <Stat label="Risk Score" value={`${project.risk_score}`} />
                  <Stat label="Critical" value={`${project.critical_findings}`} />
                  <Stat label="Open Findings" value={`${project.open_findings}`} />
                </div>

                <div className="grid gap-3 text-sm text-muted-foreground">
                  <MetaRow icon={GitBranch} label="Repository" value={project.repo_url ?? project.repository_path ?? "Not configured"} />
                  <MetaRow icon={Package2} label="Image" value={project.image_ref ?? "No image reference"} />
                  <MetaRow icon={ShieldCheck} label="Policy" value={project.policy_name ?? "No policy assigned"} />
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 rounded-[24px] border border-border/70 bg-background/40 px-4 py-3 text-sm text-muted-foreground">
                  <span>Owner team: {project.owner_team}</span>
                  <span>
                    {project.latest_scan_at ? `Last scan ${formatRelative(project.latest_scan_at)}` : "No scans executed yet"}
                  </span>
                </div>
              </div>
            </Panel>
          ))}
        </div>
      ) : null}
    </>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
      <div className="text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground">{label}</div>
      <div className="mt-3 font-display text-3xl text-foreground">{value}</div>
    </div>
  );
}

function MetaRow({
  icon: Icon,
  label,
  value,
}: {
  icon: typeof GitBranch;
  label: string;
  value: string;
}) {
  return (
    <div className="flex items-center gap-3">
      <div className="rounded-2xl border border-border/70 bg-background/40 p-2">
        <Icon className="h-4 w-4 text-sky-500 dark:text-sky-300" />
      </div>
      <div>
        <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">{label}</div>
        <div className="mt-1 text-foreground">{value}</div>
      </div>
    </div>
  );
}

function LabeledSelect({
  label,
  value,
  onChange,
  options,
  labels,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: string[];
  labels?: Record<string, string>;
}) {
  return (
    <label className="grid gap-2 text-sm">
      <span className="font-medium text-foreground">{label}</span>
      <select
        className="h-11 rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      >
        {options.map((option) => (
          <option key={option} value={option}>
            {labels?.[option] ?? option}
          </option>
        ))}
      </select>
    </label>
  );
}
