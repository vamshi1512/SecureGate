import { useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/data-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusPill } from "@/components/status-pill";
import { Button } from "@/components/ui/button";
import { useAuditQuery, usePipelineSimulationMutation, useProjectsQuery } from "@/hooks/use-securegate";
import { getErrorMessage } from "@/lib/api";
import { pipelineSimulationSchema } from "@/lib/contracts";
import { formatDateTime, formatRelative } from "@/lib/format";

export function GovernancePage() {
  const projectsQuery = useProjectsQuery();
  const auditQuery = useAuditQuery();
  const projects = projectsQuery.data ?? [];
  const audit = auditQuery.data ?? [];
  const simulatePipeline = usePipelineSimulationMutation();
  const [projectId, setProjectId] = useState("");
  const activeProjectId = projectId || projects[0]?.id || "";

  async function runSimulation() {
    const payload = pipelineSimulationSchema.parse({
      project_id: activeProjectId,
      branch: "refs/heads/main",
      commit_sha: "demo-ci-2026",
    });
    await simulatePipeline.mutateAsync(payload);
  }

  const pageError = projectsQuery.error ?? auditQuery.error;

  return (
    <>
      <PageHeader
        eyebrow="Governance"
        title="Audit actions and preview how CI would enforce security policy."
        description="Governance views connect scan outputs to operator activity, showing who changed finding states and how the same policy engine would behave inside a delivery pipeline."
      />

      {pageError ? (
        <ErrorState
          error={pageError}
          title="Governance data is unavailable"
          description="SecureGate could not retrieve project metadata or audit events."
          onRetry={() => {
            void projectsQuery.refetch();
            void auditQuery.refetch();
          }}
        />
      ) : null}

      {projectsQuery.isLoading || auditQuery.isLoading ? (
        <LoadingState
          title="Loading governance controls"
          description="Fetching audit activity and CI policy-gate simulation context."
        />
      ) : null}

      {!projectsQuery.isLoading && !auditQuery.isLoading && !pageError && projects.length === 0 ? (
        <EmptyState
          title="No projects available for governance checks"
          description="Register a project before simulating CI gates or inspecting audit activity."
        />
      ) : null}

      {!projectsQuery.isLoading && !auditQuery.isLoading && !pageError && projects.length > 0 ? (
        <div className="grid gap-4 xl:grid-cols-[0.95fr_1.05fr]">
          <Panel title="CI Simulation" description="Run a synthetic pipeline using the same scanners and policy engine as manual scans.">
            <div className="grid gap-4">
              <label className="grid gap-2 text-sm">
                <span className="font-medium text-foreground">Project</span>
                <select
                  className="h-11 rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
                  value={activeProjectId}
                  onChange={(event) => setProjectId(event.target.value)}
                >
                  {projects.map((project) => (
                    <option key={project.id} value={project.id}>
                      {project.name}
                    </option>
                  ))}
                </select>
              </label>
              <Button onClick={runSimulation} disabled={simulatePipeline.isPending || !activeProjectId}>
                {simulatePipeline.isPending ? "Running..." : "Simulate CI gate"}
              </Button>

              {simulatePipeline.error ? (
                <div className="rounded-2xl border border-rose-500/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-700 dark:text-rose-200">
                  {getErrorMessage(simulatePipeline.error)}
                </div>
              ) : null}

              <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                <div className="text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground">Example Workflow</div>
                <pre className="mt-3 overflow-x-auto rounded-2xl bg-slate-950 px-4 py-4 text-xs text-slate-200">
{`- name: SecureGate policy gate
  run: |
    curl -X POST $SECUREGATE_URL/api/v1/ci/simulate \\
      -H "Authorization: Bearer $SECUREGATE_TOKEN" \\
      -d '{"project_id":"\${PROJECT_ID}","branch":"refs/heads/main"}'`}
                </pre>
              </div>

              {simulatePipeline.data ? (
                <div className="grid gap-4">
                  <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                    <div className="flex flex-wrap items-center gap-3">
                      <StatusPill value={simulatePipeline.data.policy_result} />
                      <span className="text-sm text-muted-foreground">{simulatePipeline.data.project_name}</span>
                    </div>
                    <div className="mt-3 text-sm text-foreground/85">
                      {simulatePipeline.data.blocking_reason ?? "Pipeline passed policy evaluation."}
                    </div>
                  </div>
                  <div className="grid gap-3">
                    {simulatePipeline.data.stages.map((stage) => (
                      <div key={stage.name} className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                        <div className="flex items-center justify-between gap-3">
                          <div className="font-medium text-foreground">{stage.name}</div>
                          <StatusPill value={stage.status} />
                        </div>
                        <div className="mt-2 text-sm text-muted-foreground">{stage.detail}</div>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <EmptyState
                  compact
                  title="No CI simulation has run yet"
                  description="Run the demo gate to see the same policy engine produce a pass, fail, or advisory outcome for a delivery pipeline."
                />
              )}
            </div>
          </Panel>

          <Panel title="Audit Log" description="High-signal operator and system events across scans, findings, and policies.">
            {audit.length > 0 ? (
              <div className="space-y-3">
                {audit.map((entry) => (
                  <div key={entry.id} className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <div className="font-medium text-foreground">{entry.message}</div>
                        <div className="mt-1 text-sm text-muted-foreground">
                          {entry.actor_email ?? "system"} • {entry.action}
                        </div>
                      </div>
                      <StatusPill value={entry.entity_type} className="capitalize" />
                    </div>
                    <div className="mt-3 text-xs text-muted-foreground">
                      {formatDateTime(entry.created_at)} • {formatRelative(entry.created_at)}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <EmptyState
                compact
                title="Audit log is empty"
                description="Once projects are created, scans run, or findings are updated, SecureGate will surface those actions here."
              />
            )}
          </Panel>
        </div>
      ) : null}
    </>
  );
}
