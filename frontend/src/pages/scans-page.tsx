import { useMemo, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/data-state";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusPill } from "@/components/status-pill";
import { useScanComparisonQuery, useScansQuery } from "@/hooks/use-securegate";
import { formatDateTime, formatRelative } from "@/lib/format";

export function ScansPage() {
  const scansQuery = useScansQuery();
  const scans = scansQuery.data ?? [];
  const [selectedId, setSelectedId] = useState<string | undefined>();
  const [baselineId, setBaselineId] = useState<string | undefined>();
  const selectedScan = scans.find((scan) => scan.id === selectedId) ?? scans[0] ?? null;
  const projectScans = useMemo(
    () => {
      const items = scansQuery.data ?? [];
      return selectedScan
        ? items.filter((scan) => scan.project_id === selectedScan.project_id && scan.id !== selectedScan.id)
        : [];
    },
    [scansQuery.data, selectedScan],
  );
  const activeBaselineId = baselineId ?? projectScans[0]?.id;
  const comparisonQuery = useScanComparisonQuery(selectedScan?.id, activeBaselineId);
  const comparison = comparisonQuery.data;

  return (
    <>
      <PageHeader
        eyebrow="Scan History"
        title="Review scan runs, stage output, and posture drift between releases."
        description="Each run preserves normalized stage counts and policy evaluation results so operators can compare regressions or improvements before delivery moves forward."
      />

      {scansQuery.isError ? (
        <ErrorState
          error={scansQuery.error}
          title="Scan history is unavailable"
          description="SecureGate could not retrieve recent scan runs for comparison."
          onRetry={() => void scansQuery.refetch()}
        />
      ) : null}

      {scansQuery.isLoading ? (
        <LoadingState
          title="Loading scan history"
          description="Fetching recent scan runs, stage output, and drift comparison context."
        />
      ) : null}

      {!scansQuery.isLoading && !scansQuery.isError && scans.length === 0 ? (
        <EmptyState
          title="No scans have been executed yet"
          description="Trigger a scan from the project registry or CI simulator to build comparison history and trend data."
        />
      ) : null}

      {!scansQuery.isLoading && !scansQuery.isError && scans.length > 0 ? (
        <div className="grid gap-4 xl:grid-cols-[0.95fr_1.05fr]">
          <Panel title="Recent Scan Runs" description="Cross-project history ordered by most recently queued run.">
            <div className="space-y-3">
              {scans.map((scan) => (
                <button
                  key={scan.id}
                  type="button"
                  onClick={() => {
                    setSelectedId(scan.id);
                    setBaselineId(undefined);
                  }}
                  className={`w-full rounded-[24px] border p-4 text-left transition ${
                    selectedScan?.id === scan.id ? "border-sky-500/30 bg-sky-500/8" : "border-border/70 bg-background/40"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-medium text-foreground">{scan.project_name}</div>
                      <div className="mt-1 text-sm text-muted-foreground">
                        {scan.summary.total_findings ?? 0} findings, queued {formatRelative(scan.queued_at)}
                      </div>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <StatusPill value={scan.trigger} />
                      <StatusPill value={scan.policy_result ?? scan.status} />
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </Panel>

          <div className="grid gap-4">
            {selectedScan ? (
              <>
                <Panel title={selectedScan.project_name} description="Selected run stage summaries and policy decision.">
                  <div className="grid gap-4 md:grid-cols-3">
                    <Stat label="Queued" value={formatDateTime(selectedScan.queued_at)} />
                    <Stat label="Duration" value={selectedScan.duration_seconds ? `${selectedScan.duration_seconds}s` : "n/a"} />
                    <Stat label="Risk Score" value={`${selectedScan.summary.risk_score ?? 0}`} />
                  </div>
                  <div className="mt-5 grid gap-3 md:grid-cols-2">
                    {selectedScan.stage_summaries.map((stage) => (
                      <div key={stage.key} className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                        <div className="flex items-center justify-between">
                          <div className="font-medium text-foreground">{stage.label}</div>
                          <StatusPill value={stage.status} />
                        </div>
                        <div className="mt-3 font-display text-3xl text-foreground">{stage.finding_count}</div>
                        <div className="mt-2 text-sm text-muted-foreground">{stage.detail}</div>
                      </div>
                    ))}
                  </div>
                </Panel>

                <Panel
                  title="Compare Against Earlier Run"
                  description="Choose a baseline run from the same project to identify new and resolved findings."
                >
                {projectScans.length > 0 ? (
                  <div className="mb-4 max-w-xs">
                    <select
                      className="h-11 w-full rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
                      value={activeBaselineId ?? ""}
                      onChange={(event) => setBaselineId(event.target.value)}
                    >
                      {projectScans.map((scan) => (
                        <option key={scan.id} value={scan.id}>
                          {formatDateTime(scan.queued_at)}
                        </option>
                      ))}
                    </select>
                  </div>
                ) : null}

                {comparisonQuery.isError ? (
                  <ErrorState
                    compact
                    error={comparisonQuery.error}
                    title="Comparison failed"
                    description="SecureGate could not compare the selected scan against its baseline."
                    onRetry={() => void comparisonQuery.refetch()}
                  />
                ) : null}

                {comparisonQuery.isLoading ? (
                  <LoadingState
                    compact
                    title="Comparing scan drift"
                    description="Calculating new, resolved, and persistent findings."
                  />
                ) : null}

                {!comparisonQuery.isLoading && !comparisonQuery.isError && comparison ? (
                  <div className="grid gap-4">
                    <div className="grid gap-4 md:grid-cols-3">
                      <Stat label="New" value={`${comparison.new_count}`} />
                      <Stat label="Resolved" value={`${comparison.resolved_count}`} />
                      <Stat label="Persistent" value={`${comparison.persistent_count}`} />
                    </div>
                    <div className="grid gap-4 md:grid-cols-2">
                      <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                        <div className="text-sm font-medium text-foreground">New Findings</div>
                        {comparison.new_findings.length > 0 ? (
                          <div className="mt-3 space-y-3">
                            {comparison.new_findings.map((finding) => (
                              <div key={finding.fingerprint} className="rounded-2xl border border-border/70 px-3 py-3">
                                <div className="flex flex-wrap gap-2">
                                  <StatusPill value={finding.severity} />
                                  <StatusPill value={finding.category} />
                                </div>
                                <div className="mt-2 text-sm text-foreground">{finding.title}</div>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <EmptyState
                            compact
                            title="No new findings"
                            description="The selected run did not introduce any new issues relative to the chosen baseline."
                          />
                        )}
                      </div>
                      <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
                        <div className="text-sm font-medium text-foreground">Resolved Findings</div>
                        {comparison.resolved_findings.length > 0 ? (
                          <div className="mt-3 space-y-3">
                            {comparison.resolved_findings.map((finding) => (
                              <div key={finding.fingerprint} className="rounded-2xl border border-border/70 px-3 py-3">
                                <div className="flex flex-wrap gap-2">
                                  <StatusPill value={finding.severity} />
                                  <StatusPill value={finding.category} />
                                </div>
                                <div className="mt-2 text-sm text-foreground">{finding.title}</div>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <EmptyState
                            compact
                            title="No resolved findings"
                            description="The selected run did not close any findings relative to the chosen baseline."
                          />
                        )}
                      </div>
                    </div>
                  </div>
                ) : (
                  <EmptyState
                    compact
                    title={projectScans.length > 0 ? "Select a baseline scan" : "No baseline available"}
                    description={
                      projectScans.length > 0
                        ? "Choose an earlier run from the same project to compare new and resolved findings."
                        : "SecureGate needs at least two runs for the same project before scan drift can be compared."
                    }
                  />
                )}
                </Panel>
              </>
            ) : null}
          </div>
        </div>
      ) : null}
    </>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
      <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">{label}</div>
      <div className="mt-3 font-display text-3xl text-foreground">{value}</div>
    </div>
  );
}
