import { Shield, ShieldAlert, ShieldCheck, Workflow } from "lucide-react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

import { useAuth } from "@/auth/auth-provider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const schema = z.object({
  email: z.string().email(),
  password: z.string().min(6),
});

type FormValues = z.infer<typeof schema>;

const accounts = [
  { label: "Admin", email: "admin@securegate.dev", password: "Admin123!" },
  { label: "Analyst", email: "analyst@securegate.dev", password: "Analyst123!" },
  { label: "Viewer", email: "viewer@securegate.dev", password: "Viewer123!" },
];

export function LoginPage() {
  const { login, error, clearError } = useAuth();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: accounts[1],
  });

  async function onSubmit(values: FormValues) {
    clearError();
    await login(values.email, values.password);
  }

  return (
    <div className="mx-auto grid min-h-screen w-full max-w-[1650px] gap-6 px-4 py-4 lg:grid-cols-[1.1fr_0.9fr] lg:px-6">
      <section className="surface-panel-elevated flex flex-col justify-between overflow-hidden p-8 lg:p-10">
        <div className="space-y-8">
          <div className="inline-flex items-center gap-3 rounded-full border border-border/70 bg-background/60 px-4 py-2 text-xs font-semibold uppercase tracking-[0.28em] text-muted-foreground">
            <Shield className="h-4 w-4 text-sky-500 dark:text-sky-300" />
            SecureGate Console
          </div>
          <div className="max-w-3xl">
            <h1 className="font-display text-5xl leading-tight text-foreground lg:text-6xl">
              Policy-aware code and container security for serious engineering teams.
            </h1>
            <p className="mt-5 max-w-2xl text-lg leading-8 text-muted-foreground">
              Run portfolio scans, enforce release gates, compare scan history, and track accepted risk from a single
              premium internal security workspace.
            </p>
          </div>
          <div className="grid gap-4 md:grid-cols-3">
            <FeatureCard icon={ShieldCheck} title="Scanner Fusion" text="Semgrep, Trivy, and secret detection normalized into one schema." />
            <FeatureCard icon={ShieldAlert} title="Policy Gates" text="Block releases when critical posture thresholds are crossed." />
            <FeatureCard icon={Workflow} title="Ops Workflow" text="Owners, accepted risk notes, trendlines, audit history, and CI simulation." />
          </div>
        </div>

        <div className="mt-8 rounded-[28px] border border-border/70 bg-background/60 p-5">
          <div className="text-xs font-semibold uppercase tracking-[0.28em] text-muted-foreground">Seeded Accounts</div>
          <div className="mt-4 grid gap-3 md:grid-cols-3">
            {accounts.map((account) => (
              <button
                key={account.email}
                type="button"
                onClick={() => form.reset(account)}
                className="rounded-2xl border border-border/70 bg-card/70 px-4 py-4 text-left transition hover:border-sky-500/30 hover:bg-card"
              >
                <div className="font-medium text-foreground">{account.label}</div>
                <div className="mt-1 text-xs text-muted-foreground">{account.email}</div>
              </button>
            ))}
          </div>
        </div>
      </section>

      <section className="surface-panel flex items-center justify-center p-8 lg:p-10">
        <div className="w-full max-w-md space-y-6">
          <div>
            <h2 className="font-display text-3xl text-foreground">Authenticate</h2>
            <p className="mt-2 text-sm leading-6 text-muted-foreground">
              Use a seeded SecureGate account to access the dashboard, findings workflow, and pipeline simulator.
            </p>
          </div>
          <form className="space-y-4" onSubmit={form.handleSubmit(onSubmit)}>
            <div className="space-y-2">
              <label className="text-sm font-medium text-foreground">Email</label>
              <Input type="email" {...form.register("email")} />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-foreground">Password</label>
              <Input type="password" {...form.register("password")} />
            </div>
            {error ? (
              <div className="rounded-2xl border border-rose-500/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-200 dark:text-rose-200">
                {error}
              </div>
            ) : null}
            <Button className="w-full" size="lg" type="submit" disabled={form.formState.isSubmitting}>
              {form.formState.isSubmitting ? "Signing in..." : "Enter SecureGate"}
            </Button>
          </form>
          <div className="rounded-[28px] border border-border/70 bg-background/60 p-5 text-sm leading-6 text-muted-foreground">
            Backend seed data initializes automatically on startup. OpenAPI docs remain available at
            <span className="ml-1 font-medium text-foreground">`/docs`</span>.
          </div>
        </div>
      </section>
    </div>
  );
}

function FeatureCard({
  icon: Icon,
  title,
  text,
}: {
  icon: typeof ShieldCheck;
  title: string;
  text: string;
}) {
  return (
    <div className="rounded-[28px] border border-border/70 bg-background/50 p-5">
      <div className="mb-4 inline-flex rounded-2xl border border-border/70 bg-card/80 p-3">
        <Icon className="h-5 w-5 text-sky-500 dark:text-sky-300" />
      </div>
      <div className="font-display text-xl text-foreground">{title}</div>
      <div className="mt-2 text-sm leading-6 text-muted-foreground">{text}</div>
    </div>
  );
}
