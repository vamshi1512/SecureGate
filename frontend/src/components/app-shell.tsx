import {
  Bot,
  GanttChartSquare,
  LogOut,
  MoonStar,
  ScanSearch,
  ScrollText,
  Shield,
  ShieldAlert,
  SunMedium,
} from "lucide-react";
import { NavLink } from "react-router-dom";

import { useAuth } from "@/auth/auth-provider";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useTheme } from "@/theme/theme-provider";

const navigation = [
  { to: "/", label: "Overview", icon: Shield },
  { to: "/projects", label: "Projects", icon: GanttChartSquare },
  { to: "/findings", label: "Findings", icon: ShieldAlert },
  { to: "/scans", label: "Scans", icon: ScanSearch },
  { to: "/policies", label: "Policies", icon: Bot },
  { to: "/governance", label: "Governance", icon: ScrollText },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const { session, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute inset-0 grid-fade opacity-70 dark:opacity-30" />
      <div className="relative mx-auto flex min-h-screen max-w-[1680px] flex-col gap-4 px-4 py-4 lg:flex-row lg:px-6">
        <aside className="surface-panel-elevated flex flex-col gap-6 p-5 lg:min-h-[calc(100vh-2rem)] lg:w-[300px]">
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-3xl bg-gradient-to-br from-sky-500 via-cyan-400 to-emerald-400 text-slate-950 shadow-xl shadow-sky-950/20">
                <Shield className="h-6 w-6" />
              </div>
              <div>
                <div className="font-display text-2xl text-foreground">SecureGate</div>
                <div className="text-sm text-muted-foreground">Code and container security operations</div>
              </div>
            </div>
            <div className="rounded-[28px] border border-border/70 bg-background/55 p-4">
              <div className="text-xs font-semibold uppercase tracking-[0.28em] text-muted-foreground">Live Posture</div>
              <p className="mt-3 text-sm leading-6 text-foreground/85">
                Policy-aware scans, risk acceptance tracking, and CI gate simulation in one operator workspace.
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <span className="rounded-full border border-border/70 bg-card/70 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.2em] text-muted-foreground">
                  Seeded Portfolio
                </span>
                <span className="rounded-full border border-border/70 bg-card/70 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.2em] text-muted-foreground">
                  Demo Mode
                </span>
              </div>
            </div>
          </div>

          <nav className="grid gap-2">
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  cn(
                    "group flex items-center gap-3 rounded-2xl border px-4 py-3 text-sm font-medium transition",
                    isActive
                      ? "border-sky-500/20 bg-gradient-to-r from-sky-500/12 to-emerald-400/8 text-foreground shadow-glow"
                      : "border-transparent text-muted-foreground hover:border-border/70 hover:bg-foreground/[0.04] hover:text-foreground",
                  )
                }
              >
                <item.icon className="h-4 w-4" />
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="mt-auto rounded-[28px] border border-border/70 bg-background/55 p-4">
            <div className="text-xs font-semibold uppercase tracking-[0.28em] text-muted-foreground">Signed In</div>
            <div className="mt-3 font-medium text-foreground">{session?.user.full_name}</div>
            <div className="text-sm text-muted-foreground">{session?.user.email}</div>
            <div className="mt-1 text-sm text-muted-foreground">{session?.user.team}</div>
            <div className="mt-4 flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={toggleTheme}>
                {theme === "dark" ? <SunMedium className="h-4 w-4" /> : <MoonStar className="h-4 w-4" />}
                {theme === "dark" ? "Light" : "Dark"}
              </Button>
              <Button variant="ghost" size="sm" onClick={logout}>
                <LogOut className="h-4 w-4" />
                Sign out
              </Button>
            </div>
          </div>
        </aside>

        <main className="flex-1 pb-8">
          <div className="mb-4 flex items-center justify-between gap-4 rounded-[28px] border border-border/70 bg-card/70 px-5 py-4 shadow-sm lg:hidden">
            <div>
              <div className="font-display text-2xl text-foreground">SecureGate</div>
              <div className="text-sm text-muted-foreground">Security posture workspace</div>
            </div>
            <Button variant="outline" size="sm" onClick={toggleTheme}>
              {theme === "dark" ? <SunMedium className="h-4 w-4" /> : <MoonStar className="h-4 w-4" />}
            </Button>
          </div>
          <div className="grid gap-4">{children}</div>
        </main>
      </div>
    </div>
  );
}
