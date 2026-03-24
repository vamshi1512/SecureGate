import { useMutation, useQuery } from "@tanstack/react-query";

import { useAuth } from "@/auth/auth-provider";
import { api } from "@/lib/api";
import type {
  FindingUpdateInput,
  PipelineSimulationInput,
  PolicyCreateInput,
  ProjectCreateInput,
  ScanCreateInput,
} from "@/lib/contracts";
import { queryClient } from "@/lib/query-client";

export function useOverviewQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["dashboard", "overview"],
    queryFn: () => api.overview(session!.access_token),
    enabled: Boolean(session?.access_token),
  });
}

export function useProjectsQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["projects"],
    queryFn: async () => (await api.projects(session!.access_token)).items,
    enabled: Boolean(session?.access_token),
  });
}

export function useCreateProjectMutation() {
  const { session } = useAuth();
  return useMutation({
    mutationFn: (payload: ProjectCreateInput) => api.createProject(session!.access_token, payload),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["projects"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
      ]);
    },
  });
}

export function usePoliciesQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["policies"],
    queryFn: async () => (await api.policies(session!.access_token)).items,
    enabled: Boolean(session?.access_token),
  });
}

export function useCreatePolicyMutation() {
  const { session } = useAuth();
  return useMutation({
    mutationFn: (payload: PolicyCreateInput) => api.createPolicy(session!.access_token, payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["policies"] });
    },
  });
}

export function useFindingsQuery(filters: {
  severity?: string;
  category?: string;
  status?: string;
  project_id?: string;
  search?: string;
}) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["findings", filters],
    queryFn: async () => {
      const params = new URLSearchParams();
      Object.entries(filters).forEach(([key, value]) => {
        if (value) {
          params.set(key, value);
        }
      });
      return (await api.findings(session!.access_token, params)).items;
    },
    enabled: Boolean(session?.access_token),
  });
}

export function useUpdateFindingMutation() {
  const { session } = useAuth();
  return useMutation({
    mutationFn: ({ findingId, payload }: { findingId: string; payload: FindingUpdateInput }) =>
      api.updateFinding(session!.access_token, findingId, payload),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["findings"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["scans"] }),
      ]);
    },
  });
}

export function useScansQuery(projectId?: string) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["scans", projectId ?? "all"],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (projectId) {
        params.set("project_id", projectId);
      }
      return (await api.scans(session!.access_token, params)).items;
    },
    enabled: Boolean(session?.access_token),
  });
}

export function useTriggerScanMutation() {
  const { session } = useAuth();
  return useMutation({
    mutationFn: (payload: ScanCreateInput) => api.createScan(session!.access_token, payload),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["scans"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["projects"] }),
        queryClient.invalidateQueries({ queryKey: ["findings"] }),
        queryClient.invalidateQueries({ queryKey: ["audit"] }),
      ]);
    },
  });
}

export function useScanComparisonQuery(scanId?: string, baselineId?: string) {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["scan-comparison", scanId, baselineId],
    queryFn: () => api.scanComparison(session!.access_token, scanId!, baselineId),
    enabled: Boolean(session?.access_token && scanId),
  });
}

export function useAuditQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["audit"],
    queryFn: async () => (await api.audit(session!.access_token)).items,
    enabled: Boolean(session?.access_token),
  });
}

export function useUsersQuery() {
  const { session } = useAuth();
  return useQuery({
    queryKey: ["users"],
    queryFn: async () => (await api.users(session!.access_token)).items,
    enabled: Boolean(session?.access_token),
  });
}

export function usePipelineSimulationMutation() {
  const { session } = useAuth();
  return useMutation({
    mutationFn: (payload: PipelineSimulationInput) => api.simulateCi(session!.access_token, payload),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["audit"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["scans"] }),
      ]);
    },
  });
}
