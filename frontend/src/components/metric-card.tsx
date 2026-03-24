import { ArrowDownLeft, ArrowUpRight, Minus } from "lucide-react";

import type { MetricCard as MetricCardType } from "@/types/api";

const toneClasses: Record<string, string> = {
  danger: "from-rose-500/20 via-rose-500/10 to-orange-500/8 border-rose-500/18",
  warning: "from-amber-500/20 via-amber-500/10 to-orange-500/8 border-amber-500/22",
  success: "from-emerald-500/18 via-emerald-500/10 to-teal-500/8 border-emerald-500/22",
  info: "from-sky-500/18 via-cyan-500/10 to-emerald-400/8 border-sky-500/18",
};

export function MetricCard({ metric }: { metric: MetricCardType }) {
  const positive = metric.delta.startsWith("+");
  const neutral = !metric.delta.includes("+") && !metric.delta.includes("-");

  return (
    <div
      className={`metric-tile relative overflow-hidden border bg-gradient-to-br p-5 ${toneClasses[metric.tone] ?? toneClasses.info}`}
    >
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-foreground/15 to-transparent" />
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs font-semibold uppercase tracking-[0.28em] text-muted-foreground">{metric.label}</div>
          <div className="mt-3 font-display text-4xl text-foreground">{metric.value}</div>
        </div>
        <div className="rounded-2xl border border-border/60 bg-background/60 p-2">
          {neutral ? (
            <Minus className="h-4 w-4 text-muted-foreground" />
          ) : positive ? (
            <ArrowUpRight className="h-4 w-4 text-emerald-400" />
          ) : (
            <ArrowDownLeft className="h-4 w-4 text-rose-400" />
          )}
        </div>
      </div>
      <div className="mt-5 text-sm font-medium text-foreground/90">{metric.delta}</div>
      <div className="mt-2 text-sm leading-6 text-muted-foreground">{metric.hint}</div>
    </div>
  );
}
