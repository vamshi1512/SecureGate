import { Suspense, lazy } from "react";
import { Route, Routes } from "react-router-dom";

import { useAuth } from "@/auth/auth-provider";
import { AppShell } from "@/components/app-shell";
import { Skeleton } from "@/components/ui/skeleton";
import { LoginPage } from "@/pages/login-page";

const DashboardPage = lazy(() => import("@/pages/dashboard-page").then((module) => ({ default: module.DashboardPage })));
const ProjectsPage = lazy(() => import("@/pages/projects-page").then((module) => ({ default: module.ProjectsPage })));
const FindingsPage = lazy(() => import("@/pages/findings-page").then((module) => ({ default: module.FindingsPage })));
const ScansPage = lazy(() => import("@/pages/scans-page").then((module) => ({ default: module.ScansPage })));
const PoliciesPage = lazy(() => import("@/pages/policies-page").then((module) => ({ default: module.PoliciesPage })));
const GovernancePage = lazy(() =>
  import("@/pages/governance-page").then((module) => ({ default: module.GovernancePage })),
);

export function App() {
  const { hydrated, session } = useAuth();

  if (!hydrated) {
    return (
      <div className="mx-auto flex min-h-screen max-w-6xl items-center justify-center px-6">
        <div className="grid w-full gap-4 md:grid-cols-3">
          <Skeleton className="h-48" />
          <Skeleton className="h-48" />
          <Skeleton className="h-48" />
        </div>
      </div>
    );
  }

  if (!session) {
    return <LoginPage />;
  }

  return (
    <AppShell>
      <Suspense fallback={<Skeleton className="h-[480px]" />}>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/projects" element={<ProjectsPage />} />
          <Route path="/findings" element={<FindingsPage />} />
          <Route path="/scans" element={<ScansPage />} />
          <Route path="/policies" element={<PoliciesPage />} />
          <Route path="/governance" element={<GovernancePage />} />
        </Routes>
      </Suspense>
    </AppShell>
  );
}
