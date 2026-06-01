/** 持仓监控数据 Hook — 持仓列表+出场信号 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getPositions, createPosition, exitPosition, getExitSignals } from "../api/position";
import { usePositionStore } from "../stores/usePositionStore";
import { REFRESH_INTERVALS } from "../utils/constants";
import type { CreatePositionRequest, ExitPositionRequest } from "../types/position";

/**
 * 拉取持仓监控页面所需数据
 * 包含: 持仓列表、出场信号历史、新增/平仓 mutations
 */
export function usePositionMonitor() {
  const queryClient = useQueryClient();
  const { statusFilter } = usePositionStore();

  const positionsQuery = useQuery({
    queryKey: ["positions", statusFilter],
    queryFn: () => getPositions(statusFilter === "all" ? undefined : statusFilter),
    refetchInterval: REFRESH_INTERVALS.POSITIONS,
  });

  const exitSignalsQuery = useQuery({
    queryKey: ["exitSignals"],
    queryFn: () => getExitSignals(),
    refetchInterval: REFRESH_INTERVALS.POSITIONS,
  });

  const createMutation = useMutation({
    mutationFn: (data: CreatePositionRequest) => createPosition(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["positions"] });
    },
  });

  const exitMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: ExitPositionRequest }) =>
      exitPosition(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["positions"] });
      queryClient.invalidateQueries({ queryKey: ["exitSignals"] });
    },
  });

  return {
    positions: positionsQuery.data ?? [],
    exitSignals: exitSignalsQuery.data ?? [],
    isLoading: positionsQuery.isLoading,
    isError: positionsQuery.isError,
    createPosition: createMutation.mutateAsync,
    exitPosition: exitMutation.mutateAsync,
    isCreating: createMutation.isPending,
    isExiting: exitMutation.isPending,
  };
}
