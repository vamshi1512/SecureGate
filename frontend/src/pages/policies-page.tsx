import { useState } from "react";
import { Gavel, Plus } from "lucide-react";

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
import { useCreatePolicyMutation, usePoliciesQuery, useProjectsQuery } from "@/hooks/use-securegate";
import { getErrorMessage } from "@/lib/api";
import { firstIssueMessage, policyCreateSchema, policyModeOptions } from "@/lib/contracts";

function createInitialPolicy() {
  return {
    name: "",
    description: "",
    mode: "blocking",
    critical_threshold: "0",
    high_threshold: "2",
    medium_threshold: "10",
    secret_threshold: "0",
    fail_on_reachable_critical: true,
    fail_on_new_critical: false,
    is_active: true,
  };
}

export function PoliciesPage() {
  const policiesQuery = usePoliciesQuery();
  const projectsQuery = useProjectsQuery();
  const policies = policiesQuery.data ?? [];
  const projects = projectsQuery.data ?? [];
  const createPolicy = useCreatePolicyMutation();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState(createInitialPolicy());
  const [formError, setFormError] = useState<string | null>(null);

  async function submit() {
    setFormError(null);
    const parsed = policyCreateSchema.safeParse({
      ...form,
      critical_threshold: Number(form.critical_threshold),
      high_threshold: Number(form.high_threshold),
      medium_threshold: Number(form.medium_threshold),
      secret_threshold: Number(form.secret_threshold),
    });
    if (!parsed.success) {
      setFormError(firstIssueMessage(parsed.error));
      return;
    }
    await createPolicy.mutateAsync(parsed.data);
    setForm(createInitialPolicy());
    setOpen(false);
  }

  const pageError = policiesQuery.error ?? projectsQuery.error;

  return (
    <>
      <PageHeader
        eyebrow="Policy Engine"
        title="Codify release gates and posture thresholds with explicit blocking rules."
        description="SecureGate policies convert normalized finding counts into pass, fail, or advisory decisions so security expectations remain transparent across repositories and CI pipelines."
        actions={
          <Dialog
            open={open}
            onOpenChange={(nextOpen) => {
              setOpen(nextOpen);
              if (!nextOpen) {
                setForm(createInitialPolicy());
                setFormError(null);
              }
            }}
          >
            <DialogTrigger asChild>
              <Button>
                <Plus className="h-4 w-4" />
                New Policy
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Create Policy</DialogTitle>
                <DialogDescription>Define thresholds that determine whether a scan blocks or advises.</DialogDescription>
              </DialogHeader>
              <div className="grid gap-4 px-6 py-5">
                {formError ? (
                  <div className="rounded-2xl border border-amber-500/25 bg-amber-500/10 px-4 py-3 text-sm text-amber-700 dark:text-amber-200">
                    {formError}
                  </div>
                ) : null}
                {createPolicy.error ? (
                  <div className="rounded-2xl border border-rose-500/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-700 dark:text-rose-200">
                    {getErrorMessage(createPolicy.error)}
                  </div>
                ) : null}
                <Input placeholder="Policy name" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
                <Textarea
                  placeholder="Description"
                  value={form.description}
                  onChange={(event) => setForm({ ...form, description: event.target.value })}
                />
                <label className="grid gap-2 text-sm">
                  <span className="font-medium text-foreground">Mode</span>
                  <select
                    className="h-11 rounded-2xl border border-border/70 bg-card px-4 text-sm text-foreground outline-none focus:ring-2 focus:ring-ring"
                    value={form.mode}
                    onChange={(event) => setForm({ ...form, mode: event.target.value })}
                  >
                    {policyModeOptions.map((mode) => (
                      <option key={mode} value={mode}>
                        {mode}
                      </option>
                    ))}
                  </select>
                </label>
                <div className="grid gap-4 md:grid-cols-2">
                  {[
                    ["critical_threshold", "Critical threshold"],
                    ["high_threshold", "High threshold"],
                    ["medium_threshold", "Medium threshold"],
                    ["secret_threshold", "Secret threshold"],
                  ].map(([key, label]) => (
                    <Input
                      key={key}
                      type="number"
                      placeholder={label}
                      value={form[key as keyof typeof form] as string}
                      onChange={(event) => setForm({ ...form, [key]: event.target.value })}
                    />
                  ))}
                </div>
                <label className="flex items-center gap-3 rounded-2xl border border-border/70 bg-background/40 px-4 py-3 text-sm">
                  <input
                    type="checkbox"
                    checked={form.fail_on_reachable_critical}
                    onChange={(event) => setForm({ ...form, fail_on_reachable_critical: event.target.checked })}
                  />
                  Fail if any reachable critical findings are present
                </label>
                <label className="flex items-center gap-3 rounded-2xl border border-border/70 bg-background/40 px-4 py-3 text-sm">
                  <input
                    type="checkbox"
                    checked={form.fail_on_new_critical}
                    onChange={(event) => setForm({ ...form, fail_on_new_critical: event.target.checked })}
                  />
                  Fail if new critical findings appear relative to the previous scan
                </label>
                <label className="flex items-center gap-3 rounded-2xl border border-border/70 bg-background/40 px-4 py-3 text-sm">
                  <input
                    type="checkbox"
                    checked={form.is_active}
                    onChange={(event) => setForm({ ...form, is_active: event.target.checked })}
                  />
                  Policy is active and available for project assignment
                </label>
                <Button onClick={submit} disabled={createPolicy.isPending}>
                  {createPolicy.isPending ? "Saving..." : "Create policy"}
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        }
      />

      {pageError ? (
        <ErrorState
          error={pageError}
          title="Policy engine configuration is unavailable"
          description="SecureGate could not load policies or the projects attached to them."
          onRetry={() => {
            void policiesQuery.refetch();
            void projectsQuery.refetch();
          }}
        />
      ) : null}

      {policiesQuery.isLoading ? (
        <LoadingState
          title="Loading policy definitions"
          description="Retrieving advisory and blocking thresholds for the SecureGate portfolio."
        />
      ) : null}

      {!policiesQuery.isLoading && !pageError && policies.length === 0 ? (
        <EmptyState
          title="No policies defined yet"
          description="Create a blocking or advisory policy to make release gates explicit across the portfolio."
          action={
            <Button onClick={() => setOpen(true)}>
              <Plus className="h-4 w-4" />
              Create first policy
            </Button>
          }
        />
      ) : null}

      {!policiesQuery.isLoading && !pageError && policies.length > 0 ? (
        <div className="grid gap-4 xl:grid-cols-2">
          {policies.map((policy) => {
            const attachedProjects = projects.filter((project) => project.policy_id === policy.id).length;
            return (
              <Panel
                key={policy.id}
                title={policy.name}
                description={policy.description}
                action={
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <Gavel className="h-4 w-4 text-sky-500 dark:text-sky-300" />
                    {attachedProjects} projects
                  </div>
                }
              >
                <div className="grid gap-4">
                  <div className="flex flex-wrap gap-2">
                    <StatusPill value={policy.mode} />
                    <StatusPill value={policy.is_active ? "pass" : "advisory"} />
                  </div>
                  <div className="grid gap-4 md:grid-cols-4">
                    <Threshold label="Critical" value={policy.critical_threshold} />
                    <Threshold label="High" value={policy.high_threshold} />
                    <Threshold label="Medium" value={policy.medium_threshold} />
                    <Threshold label="Secret" value={policy.secret_threshold} />
                  </div>
                  <div className="grid gap-3 rounded-[24px] border border-border/70 bg-background/40 p-4 text-sm">
                    <RuleLine enabled={policy.fail_on_reachable_critical} text="Reachable criticals participate in the gate." />
                    <RuleLine enabled={policy.fail_on_new_critical} text="New criticals are compared against the previous scan." />
                  </div>
                </div>
              </Panel>
            );
          })}
        </div>
      ) : null}
    </>
  );
}

function Threshold({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-[24px] border border-border/70 bg-background/40 p-4">
      <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">{label}</div>
      <div className="mt-3 font-display text-3xl text-foreground">{value}</div>
    </div>
  );
}

function RuleLine({ enabled, text }: { enabled: boolean; text: string }) {
  return (
    <div className="flex items-center justify-between gap-4">
      <span className="text-foreground">{text}</span>
      <StatusPill value={enabled ? "pass" : "advisory"} />
    </div>
  );
}
