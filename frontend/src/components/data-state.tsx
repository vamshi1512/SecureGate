import type { LucideIcon } from "lucide-react";
import { AlertTriangle, Inbox, LoaderCircle } from "lucide-react";

import { getErrorMessage } from "@/lib/api";
import { cn } from "@/lib/utils";

import { Button } from "./ui/button";
import { Skeleton } from "./ui/skeleton";

export function LoadingState({
  title = "Loading data",
  description = "SecureGate is fetching the latest posture snapshot.",
  compact = false,
}: {
  title?: string;
  description?: string;
  compact?: boolean;
}) {
  return (
    <div
      className={cn(
        "rounded-[24px] border border-border/70 bg-background/40 p-6",
        compact ? "grid gap-4" : "grid gap-5 p-8",
      )}
    >
      <div className="flex items-center gap-3">
        <div className="rounded-2xl border border-border/70 bg-card/80 p-3">
          <LoaderCircle className="h-5 w-5 animate-spin text-sky-500 dark:text-sky-300" />
        </div>
        <div>
          <div className="font-medium text-foreground">{title}</div>
          <div className="text-sm text-muted-foreground">{description}</div>
        </div>
      </div>
      <div className="grid gap-3">
        <Skeleton className="h-16 rounded-2xl" />
        <Skeleton className="h-16 rounded-2xl" />
        {!compact ? <Skeleton className="h-16 rounded-2xl" /> : null}
      </div>
    </div>
  );
}

export function EmptyState({
  title,
  description,
  icon: Icon = Inbox,
  action,
  compact = false,
}: {
  title: string;
  description: string;
  icon?: LucideIcon;
  action?: React.ReactNode;
  compact?: boolean;
}) {
  return (
    <div
      className={cn(
        "rounded-[24px] border border-dashed border-border/70 bg-background/25 text-center",
        compact ? "px-6 py-8" : "px-8 py-12",
      )}
    >
      <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-3xl border border-border/70 bg-card/80">
        <Icon className="h-6 w-6 text-sky-500 dark:text-sky-300" />
      </div>
      <h3 className="mt-4 font-display text-2xl text-foreground">{title}</h3>
      <p className="mx-auto mt-3 max-w-xl text-sm leading-6 text-muted-foreground">{description}</p>
      {action ? <div className="mt-5 flex justify-center">{action}</div> : null}
    </div>
  );
}

export function ErrorState({
  error,
  title = "Unable to load this view",
  description = "The latest SecureGate data could not be retrieved.",
  onRetry,
  compact = false,
}: {
  error: unknown;
  title?: string;
  description?: string;
  onRetry?: () => void;
  compact?: boolean;
}) {
  return (
    <div
      className={cn(
        "rounded-[24px] border border-rose-500/25 bg-rose-500/8",
        compact ? "p-5" : "p-6",
      )}
    >
      <div className="flex items-start gap-3">
        <div className="rounded-2xl border border-rose-500/25 bg-rose-500/10 p-3">
          <AlertTriangle className="h-5 w-5 text-rose-500 dark:text-rose-300" />
        </div>
        <div className="min-w-0 flex-1">
          <div className="font-medium text-foreground">{title}</div>
          <div className="mt-1 text-sm text-muted-foreground">{description}</div>
          <div className="mt-3 text-sm text-rose-700 dark:text-rose-200">{getErrorMessage(error)}</div>
          {onRetry ? (
            <Button className="mt-4" size="sm" variant="outline" onClick={onRetry}>
              Retry
            </Button>
          ) : null}
        </div>
      </div>
    </div>
  );
}
