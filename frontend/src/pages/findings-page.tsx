import { useDeferredValue, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/data-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusPill } from "@/components/status-pill";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { useFindingsQuery, useProjectsQuery, useUpdateFindingMutation, useUsersQuery } from "@/hooks/use-securegate";
import {
  findingCategoryOptions,
  findingSeverityOptions,
  findingStatusOptions,
  findingUpdateSchema,
  firstIssueMessage,
  normalizeOptionalText,
} from "@/lib/contracts";
import { getErrorMessage } from "@/lib/api";
import { formatDateTime, formatRelative } from "@/lib/format";
import type { Finding } from "@/types/api";

export function FindingsPage() {
  const [search, setSearch] = useState("");
  const deferredSearch = useDeferredValue(search);
  const [severity, setSeverity] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [projectId, setProjectId] = useState("");
  const projectsQuery = useProjectsQuery();
  const findingsQuery = useFindingsQuery({
    severity: severity || undefined,
    category: category || undefined,
    status: status || undefined,
    project_id: projectId || undefined,
    search: deferredSearch || undefined,
  });
  const usersQuery = useUsersQuery();
  const projects = projectsQuery.data ?? [];
  const findings = findingsQuery.data ?? [];
  const users = usersQuery.data ?? [];
  const updateFinding = useUpdateFindingMutation();
  const [selectedFindingId, setSelectedFindingId] = useState<string>("");
  const [formError, setFormError] = useState<string | null>(null);
  const [draft, setDraft] = useState<{
    findingId: string;
    notes: string;
    ownerId: string;
    findingStatus: string;
    acceptedReason: string;
  } | null>(null);
  const selectedFinding = findings.find((finding) => finding.id === selectedFindingId) ?? findings[0] ?? null;
  const currentDraft =
    selectedFinding && draft?.findingId === selectedFinding.id
      ? draft
      : selectedFinding
        ? {
            findingId: selectedFinding.id,
            notes: selectedFinding.remediation_notes,
            ownerId: selectedFinding.owner?.id ?? "",
            findingStatus: selectedFinding.status,
            acceptedReason: selectedFinding.accepted_reason ?? "",
          }
        : null;

  async function saveFinding() {
    if (!selectedFinding) {
      return;
    }
    setFormError(null);
    const parsed = findingUpdateSchema.safeParse({
      status: currentDraft?.findingStatus || undefined,
      owner_id: normalizeOptionalText(currentDraft?.ownerId ?? ""),
      remediation_notes: currentDraft?.notes ?? "",
      accepted_reason: normalizeOptionalText(currentDraft?.acceptedReason ?? ""),
    });
    if (!parsed.success) {
      setFormError(firstIssueMessage(parsed.error));
      return;
    }
    const updated = await updateFinding.mutateAsync({
      findingId: selectedFinding.id,
      payload: parsed.data,
    });
    setSelectedFindingId(updated.id);
    setDraft({
      findingId: updated.id,
      notes: updated.remediation_notes,
      ownerId: updated.owner?.id ?? "",
      findingStatus: updated.status,
      acceptedReason: updated.accepted_reason ?? "",
    });
  }

  function selectFinding(finding: Finding) {
    setFormError(null);
    setSelectedFindingId(finding.id);
    setDraft({
      findingId: finding.id,
      notes: finding.remediation_notes,
      ownerId: finding.owner?.id ?? "",
      findingStatus: finding.status,
      acceptedReason: finding.accepted_reason ?? "",
    });
  }

  const pageError = findingsQuery.error ?? projectsQuery.error ?? usersQuery.error;

  return (
    <>
      <PageHeader
        eyebrow="Findings Workflow"
        title="Triage, assign, and document remediation at the finding level."
        description="Filter the latest findings across code, dependencies, containers, and secrets, then capture owners, accepted risk decisions, and remediation notes without leaving the posture view."
      />

      {pageError ? (
        <ErrorState
          error={pageError}
          title="Findings workflow is unavailable"
          description="SecureGate could not load the latest triage data, project filters, or assignment roster."
          onRetry={() => {
            void findingsQuery.refetch();
            void projectsQuery.refetch();
            void usersQuery.refetch();
          }}
        />
      ) : null}

      {findingsQuery.isLoading ? (
        <LoadingState
          title="Loading latest findings"
          description="Fetching the current posture snapshot and remediation workflow metadata."
        />
      ) : null}

      {!findingsQuery.isLoading && !pageError ? (
        <div className="grid gap-4 xl:grid-cols-[1.45fr_0.85fr]">
          <Panel title="Active Findings" description="Latest findings only, filtered across the current project posture snapshot.">
            <div className="mb-4 grid gap-3 md:grid-cols-5">
              <Input placeholder="Search title, file, package" value={search} onChange={(event) => setSearch(event.target.value)} />
              <Select value={severity} onChange={setSeverity} options={["", ...findingSeverityOptions]} />
              <Select value={category} onChange={setCategory} options={["", ...findingCategoryOptions]} />
              <Select value={status} onChange={setStatus} options={["", ...findingStatusOptions]} />
              <Select
                value={projectId}
                onChange={setProjectId}
                options={["", ...projects.map((project) => project.id)]}
                labels={Object.fromEntries(projects.map((project) => [project.id, project.name]))}
              />
            </div>

            {findings.length === 0 ? (
              <EmptyState
                compact
                title="No findings match the current filters"
                description="Adjust severity, category, status, or project filters to broaden the posture snapshot."
              />
            ) : (
              <div className="overflow-hidden rounded-[24px] border border-border/70">
                <table className="w-full text-left text-sm">
                  <thead className="bg-muted/60 text-muted-foreground">
                    <tr>
                      <th className="px-4 py-3 font-medium">Finding</th>
                      <th className="px-4 py-3 font-medium">Project</th>
                      <th className="px-4 py-3 font-medium">Scanner</th>
                      <th className="px-4 py-3 font-medium">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {findings.map((finding) => (
                      <tr
                        key={finding.id}
                        className={`cursor-pointer border-t border-border/70 transition hover:bg-muted/40 ${
                          selectedFinding?.id === finding.id ? "bg-muted/50" : ""
                        }`}
                        onClick={() => selectFinding(finding)}
                      >
                        <td className="px-4 py-4">
                          <div className="flex flex-wrap items-center gap-2">
                            <StatusPill value={finding.severity} />
                            <StatusPill value={finding.category} />
                          </div>
                          <div className="mt-3 font-medium text-foreground">{finding.title}</div>
                          <div className="mt-1 text-xs text-muted-foreground">
                            {finding.file_path ?? finding.package_name ?? "Scanner metadata only"}
                          </div>
                        </td>
                        <td className="px-4 py-4 text-foreground">{finding.project_name}</td>
                        <td className="px-4 py-4 text-muted-foreground">{finding.scanner}</td>
                        <td className="px-4 py-4">
                          <StatusPill value={finding.status} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Panel>

          <Panel
            title={selectedFinding ? "Finding Detail" : "No Finding Selected"}
            description={
              selectedFinding
                ? "Document owners, remediation progress, and accepted risk context."
                : "Select a finding to inspect and update."
            }
          >
            {selectedFinding ? (
              <div className="grid gap-5">
              {formError ? (
                <div className="rounded-2xl border border-amber-500/25 bg-amber-500/10 px-4 py-3 text-sm text-amber-700 dark:text-amber-200">
                  {formError}
                </div>
              ) : null}
              {updateFinding.error ? (
                <div className="rounded-2xl border border-rose-500/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-700 dark:text-rose-200">
                  {getErrorMessage(updateFinding.error)}
                </div>
              ) : null}
              <div>
                <div className="flex flex-wrap gap-2">
                  <StatusPill value={selectedFinding.severity} />
                  <StatusPill value={selectedFinding.category} />
                  <StatusPill value={selectedFinding.status} />
                </div>
                <h2 className="mt-4 font-display text-2xl text-foreground">{selectedFinding.title}</h2>
                <p className="mt-3 text-sm leading-6 text-muted-foreground">{selectedFinding.description}</p>
              </div>

              <div className="grid gap-3 rounded-[24px] border border-border/70 bg-background/40 p-4 text-sm">
                <Metadata label="Project" value={selectedFinding.project_name} />
                <Metadata label="First seen" value={formatDateTime(selectedFinding.first_seen_at)} />
                <Metadata label="Last seen" value={formatRelative(selectedFinding.last_seen_at)} />
                <Metadata label="Location" value={selectedFinding.file_path ?? selectedFinding.package_name ?? "n/a"} />
                <Metadata label="Fix version" value={selectedFinding.fix_version ?? "n/a"} />
                <Metadata label="CVE" value={selectedFinding.cve ?? "n/a"} />
              </div>

              <label className="grid gap-2 text-sm">
                <span className="font-medium text-foreground">Owner</span>
                <select
                  className="h-11 rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
                  value={currentDraft?.ownerId ?? ""}
                  onChange={(event) =>
                    setDraft((current) =>
                      selectedFinding
                        ? { ...(current ?? currentDraft)!, findingId: selectedFinding.id, ownerId: event.target.value }
                        : current,
                    )
                  }
                >
                  <option value="">Unassigned</option>
                  {users.map((user) => (
                    <option key={user.id} value={user.id}>
                      {user.full_name}
                    </option>
                  ))}
                </select>
              </label>

              <label className="grid gap-2 text-sm">
                <span className="font-medium text-foreground">Status</span>
                <select
                  className="h-11 rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
                  value={currentDraft?.findingStatus ?? selectedFinding.status}
                  onChange={(event) =>
                    setDraft((current) =>
                      selectedFinding
                        ? {
                            ...(current ?? currentDraft)!,
                            findingId: selectedFinding.id,
                            findingStatus: event.target.value,
                          }
                        : current,
                    )
                  }
                >
                  {findingStatusOptions.map((value) => (
                    <option key={value} value={value}>
                      {value.replaceAll("_", " ")}
                    </option>
                  ))}
                </select>
              </label>

              <label className="grid gap-2 text-sm">
                <span className="font-medium text-foreground">Remediation Notes</span>
                <Textarea
                  value={currentDraft?.notes ?? ""}
                  onChange={(event) =>
                    setDraft((current) =>
                      selectedFinding
                        ? { ...(current ?? currentDraft)!, findingId: selectedFinding.id, notes: event.target.value }
                        : current,
                    )
                  }
                  rows={5}
                />
              </label>

              {currentDraft?.findingStatus === "accepted_risk" ? (
                <label className="grid gap-2 text-sm">
                  <span className="font-medium text-foreground">Accepted Risk Reason</span>
                  <Textarea
                    value={currentDraft?.acceptedReason ?? ""}
                    onChange={(event) =>
                      setDraft((current) =>
                        selectedFinding
                          ? {
                              ...(current ?? currentDraft)!,
                              findingId: selectedFinding.id,
                              acceptedReason: event.target.value,
                            }
                          : current,
                      )
                    }
                    rows={4}
                  />
                </label>
              ) : null}

              {selectedFinding.remediation ? (
                <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                  <div className="text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground">Recommended Remediation</div>
                  <p className="mt-3 text-sm leading-6 text-foreground/85">{selectedFinding.remediation}</p>
                </div>
              ) : null}

                <Button onClick={saveFinding} disabled={updateFinding.isPending}>
                  {updateFinding.isPending ? "Saving..." : "Update finding"}
                </Button>
              </div>
            ) : (
              <EmptyState
                compact
                title="No finding selected"
                description="Select a finding from the table to review evidence, assign ownership, and update remediation workflow state."
              />
            )}
          </Panel>
        </div>
      ) : null}
    </>
  );
}

function Metadata({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">{label}</div>
      <div className="mt-1 text-foreground">{value}</div>
    </div>
  );
}

function Select({
  value,
  onChange,
  options,
  labels,
}: {
  value: string;
  onChange: (value: string) => void;
  options: string[];
  labels?: Record<string, string>;
}) {
  return (
    <select
      className="h-11 rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
      value={value}
      onChange={(event) => onChange(event.target.value)}
    >
      {options.map((option) => (
        <option key={option || "all"} value={option}>
          {option ? labels?.[option] ?? option.replaceAll("_", " ") : "All"}
        </option>
      ))}
    </select>
  );
}
