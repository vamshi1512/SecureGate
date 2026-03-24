import type {
  AuditEntry,
  AuthSession,
  DashboardOverview,
  Finding,
  ListResponse,
  PipelineSimulation,
  Policy,
  Project,
  Scan,
  ScanComparison,
  User,
} from "@/types/api";
import type {
  FindingUpdateInput,
  PipelineSimulationInput,
  PolicyCreateInput,
  ProjectCreateInput,
  ScanCreateInput,
} from "@/lib/contracts";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getErrorMessage(error: unknown, fallback = "Request failed"): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message || fallback;
  }
  return fallback;
}

async function request<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let message = "Request failed";
    try {
      const body = await response.json();
      message = body.error?.message ?? message;
    } catch {
      message = response.statusText || message;
    }
    throw new ApiError(message, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export const api = {
  login(email: string, password: string) {
    return request<AuthSession>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },
  me(token: string) {
    return request<User>("/auth/me", { method: "GET" }, token);
  },
  users(token: string) {
    return request<ListResponse<User>>("/auth/users", { method: "GET" }, token);
  },
  overview(token: string) {
    return request<DashboardOverview>("/dashboard/overview", { method: "GET" }, token);
  },
  projects(token: string) {
    return request<ListResponse<Project>>("/projects", { method: "GET" }, token);
  },
  createProject(token: string, payload: ProjectCreateInput) {
    return request<Project>("/projects", { method: "POST", body: JSON.stringify(payload) }, token);
  },
  policies(token: string) {
    return request<ListResponse<Policy>>("/policies", { method: "GET" }, token);
  },
  createPolicy(token: string, payload: PolicyCreateInput) {
    return request<Policy>("/policies", { method: "POST", body: JSON.stringify(payload) }, token);
  },
  findings(token: string, params: URLSearchParams) {
    return request<ListResponse<Finding>>(`/findings?${params.toString()}`, { method: "GET" }, token);
  },
  updateFinding(token: string, findingId: string, payload: FindingUpdateInput) {
    return request<Finding>(`/findings/${findingId}`, { method: "PATCH", body: JSON.stringify(payload) }, token);
  },
  scans(token: string, params: URLSearchParams) {
    return request<ListResponse<Scan>>(`/scans?${params.toString()}`, { method: "GET" }, token);
  },
  createScan(token: string, payload: ScanCreateInput) {
    return request<Scan>("/scans", { method: "POST", body: JSON.stringify(payload) }, token);
  },
  scan(token: string, scanId: string) {
    return request<Scan>(`/scans/${scanId}`, { method: "GET" }, token);
  },
  scanComparison(token: string, scanId: string, baselineId?: string) {
    const params = new URLSearchParams();
    if (baselineId) {
      params.set("baseline_id", baselineId);
    }
    const suffix = params.toString() ? `?${params.toString()}` : "";
    return request<ScanComparison>(`/scans/${scanId}/compare${suffix}`, { method: "GET" }, token);
  },
  audit(token: string) {
    return request<ListResponse<AuditEntry>>("/audit", { method: "GET" }, token);
  },
  simulateCi(token: string, payload: PipelineSimulationInput) {
    return request<PipelineSimulation>("/ci/simulate", { method: "POST", body: JSON.stringify(payload) }, token);
  },
};
