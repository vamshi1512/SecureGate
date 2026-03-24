export function PageHeader({
  eyebrow,
  title,
  description,
  actions,
}: {
  eyebrow: string;
  title: string;
  description: string;
  actions?: React.ReactNode;
}) {
  return (
    <div className="surface-panel relative overflow-hidden flex flex-col gap-5 p-6 lg:flex-row lg:items-end lg:justify-between">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_10%_10%,rgba(56,189,248,0.12),transparent_26%),radial-gradient(circle_at_90%_15%,rgba(16,185,129,0.1),transparent_22%)]" />
      <div className="relative max-w-3xl">
        <div className="inline-flex items-center rounded-full border border-border/70 bg-background/55 px-4 py-2 text-xs font-semibold uppercase tracking-[0.32em] text-muted-foreground">
          {eyebrow}
        </div>
        <h1 className="mt-3 font-display text-3xl leading-tight text-foreground lg:text-4xl">{title}</h1>
        <p className="mt-3 max-w-2xl text-sm leading-6 text-muted-foreground lg:text-base">{description}</p>
      </div>
      {actions ? <div className="relative flex flex-wrap items-center gap-3">{actions}</div> : null}
    </div>
  );
}
