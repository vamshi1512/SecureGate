import { cn } from "@/lib/utils";

const toneMap: Record<string, string> = {
  critical: "border-rose-500/30 bg-rose-500/12 text-rose-700 dark:text-rose-200",
  high: "border-orange-500/30 bg-orange-500/12 text-orange-700 dark:text-orange-200",
  medium: "border-amber-500/30 bg-amber-500/12 text-amber-700 dark:text-amber-200",
  low: "border-sky-500/30 bg-sky-500/12 text-sky-700 dark:text-sky-200",
  info: "border-slate-400/30 bg-slate-500/10 text-slate-700 dark:text-slate-200",
  open: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  in_review: "border-amber-500/25 bg-amber-500/10 text-amber-700 dark:text-amber-200",
  resolved: "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-200",
  accepted_risk: "border-violet-500/25 bg-violet-500/10 text-violet-700 dark:text-violet-200",
  pass: "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-200",
  fail: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  advisory: "border-amber-500/25 bg-amber-500/10 text-amber-700 dark:text-amber-200",
  passed: "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-200",
  blocked: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  queued: "border-slate-400/25 bg-slate-500/10 text-slate-700 dark:text-slate-200",
  running: "border-sky-500/25 bg-sky-500/10 text-sky-700 dark:text-sky-200",
  completed: "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-200",
  failed: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  code: "border-sky-500/25 bg-sky-500/10 text-sky-700 dark:text-sky-200",
  dependency: "border-orange-500/25 bg-orange-500/10 text-orange-700 dark:text-orange-200",
  container: "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-200",
  secret: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  blocking: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  production: "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  staging: "border-amber-500/25 bg-amber-500/10 text-amber-700 dark:text-amber-200",
  development: "border-sky-500/25 bg-sky-500/10 text-sky-700 dark:text-sky-200",
  "tier-0": "border-rose-500/25 bg-rose-500/10 text-rose-700 dark:text-rose-200",
  "tier-1": "border-orange-500/25 bg-orange-500/10 text-orange-700 dark:text-orange-200",
  "tier-2": "border-sky-500/25 bg-sky-500/10 text-sky-700 dark:text-sky-200",
  manual: "border-slate-400/25 bg-slate-500/10 text-slate-700 dark:text-slate-200",
  ci: "border-cyan-500/25 bg-cyan-500/10 text-cyan-700 dark:text-cyan-200",
  scheduled: "border-indigo-500/25 bg-indigo-500/10 text-indigo-700 dark:text-indigo-200",
  project: "border-cyan-500/25 bg-cyan-500/10 text-cyan-700 dark:text-cyan-200",
  finding: "border-orange-500/25 bg-orange-500/10 text-orange-700 dark:text-orange-200",
  scan: "border-emerald-500/25 bg-emerald-500/10 text-emerald-700 dark:text-emerald-200",
  policy: "border-violet-500/25 bg-violet-500/10 text-violet-700 dark:text-violet-200",
};

export function StatusPill({ value, className }: { value: string | null | undefined; className?: string }) {
  if (!value) {
    return null;
  }

  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em]",
        toneMap[value] ?? "border-border bg-muted text-muted-foreground",
        className,
      )}
    >
      {value.replaceAll("_", " ")}
    </span>
  );
}
