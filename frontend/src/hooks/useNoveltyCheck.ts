import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/apiClient";
import { useExperimentStore } from "@/store/experimentStore";
import type { NoveltyCheckResponse } from "@/types/api";

export function useTriggerNoveltyCheck(experimentId: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<{ task_id: string }>(`/experiments/${experimentId}/search`, {}),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["novelty", experimentId] });
    },
  });
}

export function useNoveltyResult(experimentId: string | null) {
  const { setNoveltyResult } = useExperimentStore();

  return useQuery<NoveltyCheckResponse>({
    queryKey: ["novelty", experimentId],
    queryFn: () => api.get<NoveltyCheckResponse>(`/experiments/${experimentId}/search`),
    enabled: !!experimentId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (!status || status === "searching") return 500;
      return false;
    },
    select: (data) => {
      if (data.novelty) setNoveltyResult(data.novelty);
      return data;
    },
  });
}
