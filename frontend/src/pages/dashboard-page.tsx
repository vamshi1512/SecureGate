import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { EmptyState, ErrorState, LoadingState } from "@/components/data-state";
import { MetricCard } from "@/components/metric-card";
import { PageHeader } from "@/components/page-header";
import { Panel } from "@/components/panel";
import { StatusPill } from "@/components/status-pill";
import { useOverviewQuery } from "@/hooks/use-securegate";
import { formatCompactNumber, formatDate, formatRelative } from "@/lib/format";

const severityColors: Record<string, string> = {
  critical: "#fb7185",
  high: "#fb923c",
  medium: "#f59e0b",
  low: "#38bdf8",
  info: "#94a3b8",
};

const axisStyle = {
  stroke: "hsl(var(--muted-foreground))",
  fontSize: 12,
};

const tooltipStyle = {
  background: "hsl(var(--card))",
  borderColor: "hsl(var(--border))",
  borderRadius: 18,
};

export function DashboardPage() {
  const overviewQuery = useOverviewQuery();
  const data = overviewQuery.data;

  if (overviewQuery.isLoading) {
    return <LoadingState title="Loading security posture" description="SecureGate is aggregating trends, findings, and release-gate outcomes." />;
  }

  if (overviewQuery.isError) {
    return (
      <ErrorState
        error={overviewQuery.error}
        title="Dashboard data is unavailable"
        description="The portfolio overview could not be assembled from the SecureGate API."
        onRetry={() => void overviewQuery.refetch()}
      />
    );
  }

  if (!data || data.metrics.length === 0) {
    return (
      <EmptyState
        title="No posture data available yet"
        description="Run an initial scan or seed the demo portfolio to populate severity trends, compliance, and risk metrics."
      />
    );
  }

  return (
    <>
      <PageHeader
        eyebrow="Security Posture"
        title="Portfolio-wide scanning, enforcement, and remediation visibility."
        description="SecureGate normalizes code, dependency, container, and secret findings into a single operator view so release gates, trend tracking, and remediation ownership stay aligned."
      />

      <div className="grid gap-4 xl:grid-cols-4">
        {data.metrics.map((metric) => (
          <MetricCard key={metric.label} metric={metric} />
        ))}
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.35fr_0.95fr]">
        <Panel title="Risk Trend" description="Severity posture aggregated from completed scans across the portfolio.">
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="timestamp" tickFormatter={formatDate} {...axisStyle} />
                <YAxis {...axisStyle} />
                <Tooltip contentStyle={tooltipStyle} labelFormatter={(value) => formatDate(String(value))} />
                {(["critical", "high", "medium", "low"] as const).map((key) => (
                  <Area
                    key={key}
                    type="monotone"
                    dataKey={key}
                    stackId="severity"
                    stroke={severityColors[key]}
                    fill={severityColors[key]}
                    fillOpacity={0.22}
                    strokeWidth={2}
                  />
                ))}
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>

        <Panel title="Exposure Surface" description="Latest-scan counts by scanner domain.">
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.category_breakdown}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="category" {...axisStyle} />
                <YAxis {...axisStyle} />
                <Tooltip contentStyle={tooltipStyle} />
                <Bar dataKey="count" radius={[10, 10, 0, 0]}>
                  {data.category_breakdown.map((entry) => (
                    <Cell
                      key={entry.category}
                      fill={
                        entry.category === "code"
                          ? "#38bdf8"
                          : entry.category === "dependency"
                            ? "#f97316"
                            : entry.category === "container"
                              ? "#10b981"
                              : "#fb7185"
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.2fr_0.8fr]">
        <Panel title="Most Vulnerable Projects" description="Risk score combines severity weighting and accepted-risk exclusions from the latest scans.">
          <div className="overflow-hidden rounded-[24px] border border-border/70">
            <table className="w-full text-left text-sm">
              <thead className="bg-muted/60 text-muted-foreground">
                <tr>
                  <th className="px-4 py-3 font-medium">Project</th>
                  <th className="px-4 py-3 font-medium">Risk</th>
                  <th className="px-4 py-3 font-medium">Critical</th>
                  <th className="px-4 py-3 font-medium">Findings</th>
                  <th className="px-4 py-3 font-medium">Gate</th>
                </tr>
              </thead>
              <tbody>
                {data.vulnerable_projects.map((project) => (
                  <tr key={project.id} className="border-t border-border/70">
                    <td className="px-4 py-4">
                      <div className="font-medium text-foreground">{project.name}</div>
                      <div className="mt-1 flex flex-wrap gap-2">
                        <StatusPill value={project.tier} />
                        <span className="text-xs text-muted-foreground">{project.owner_team}</span>
                      </div>
                    </td>
                    <td className="px-4 py-4 font-display text-2xl text-foreground">{project.risk_score}</td>
                    <td className="px-4 py-4 text-foreground">{project.critical_findings}</td>
                    <td className="px-4 py-4 text-foreground">{project.open_findings}</td>
                    <td className="px-4 py-4">
                      <StatusPill value={project.policy_result} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>

        <div className="grid gap-4">
          <Panel title="Compliance Summary" description="Release-gate status across the latest scan for each project.">
            <div className="flex items-center gap-6">
              <div className="h-[220px] w-[220px]">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data.compliance_summary}
                      dataKey="count"
                      nameKey="label"
                      innerRadius={52}
                      outerRadius={86}
                      paddingAngle={4}
                    >
                      {data.compliance_summary.map((entry) => (
                        <Cell
                          key={entry.label}
                          fill={entry.label === "pass" ? "#10b981" : entry.label === "fail" ? "#fb7185" : "#f59e0b"}
                        />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={tooltipStyle} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="grid gap-3">
                {data.compliance_summary.map((entry) => (
                  <div key={entry.label} className="rounded-2xl border border-border/70 bg-background/40 px-4 py-3">
                    <div className="text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground">{entry.label}</div>
                    <div className="mt-2 font-display text-2xl text-foreground">{entry.count}</div>
                  </div>
                ))}
              </div>
            </div>
          </Panel>

          <Panel title="Recent Scans" description="Newest completed or queued scan activity across the portfolio.">
            <div className="space-y-3">
              {data.recent_scans.map((scan) => (
                <div key={scan.id} className="rounded-[24px] border border-border/70 bg-background/40 p-4">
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
                </div>
              ))}
            </div>
          </Panel>
        </div>
      </div>

      <Panel title="Severity Mix" description="Snapshot severity totals from the latest project scans.">
        <div className="grid gap-4 md:grid-cols-5">
          {data.severity_breakdown.map((bucket) => (
            <div key={bucket.severity} className="rounded-[24px] border border-border/70 bg-background/40 p-5">
              <div className="flex items-center justify-between">
                <StatusPill value={bucket.severity} />
                <div className="h-3 w-3 rounded-full" style={{ backgroundColor: severityColors[bucket.severity] }} />
              </div>
              <div className="mt-5 font-display text-4xl text-foreground">{formatCompactNumber(bucket.count)}</div>
            </div>
          ))}
        </div>
      </Panel>
    </>
  );
}
