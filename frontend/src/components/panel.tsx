import { cn } from "@/lib/utils";

export function Panel({
  title,
  description,
  children,
  className,
  action,
}: {
  title: string;
  description?: string;
  children: React.ReactNode;
  className?: string;
  action?: React.ReactNode;
}) {
  return (
    <section className={cn("surface-panel relative overflow-hidden p-5 lg:p-6", className)}>
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(56,189,248,0.08),transparent_28%)] dark:bg-[radial-gradient(circle_at_top_right,rgba(56,189,248,0.1),transparent_30%)]" />
      <div className="relative mb-5 flex items-start justify-between gap-4">
        <div>
          <h2 className="font-display text-xl text-foreground">{title}</h2>
          {description ? <p className="mt-2 text-sm text-muted-foreground">{description}</p> : null}
        </div>
        {action}
      </div>
      <div className="relative">{children}</div>
    </section>
  );
}
