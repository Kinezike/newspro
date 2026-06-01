/** 轮动雷达数据 Hook — 并行拉取 4 个数据源 */

import { useQueries } from "@tanstack/react-query";
import { getTopSignals, getResonanceSignals, getRecentPolicies, getSectors } from "../api/radar";
import { useRadarStore } from "../stores/useRadarStore";
import { REFRESH_INTERVALS } from "../utils/constants";

/**
 * 并行拉取轮动雷达页面所需的全部数据
 * 包含: Top N 信号、共振信号、最新政策、板块列表
 */
export function useRadarData() {
  const { topN, sectorTypeFilter } = useRadarStore();

  const results = useQueries({
    queries: [
      {
        queryKey: ["signals", "top", topN],
        queryFn: () => getTopSignals(topN),
        refetchInterval: REFRESH_INTERVALS.SIGNALS,
      },
      {
        queryKey: ["signals", "resonance"],
        queryFn: () => getResonanceSignals(),
        refetchInterval: REFRESH_INTERVALS.SIGNALS,
      },
      {
        queryKey: ["policies", "recent"],
        queryFn: () => getRecentPolicies(7),
        refetchInterval: REFRESH_INTERVALS.FUND_FLOWS,
      },
      {
        queryKey: ["sectors", "list", sectorTypeFilter],
        queryFn: () => getSectors(sectorTypeFilter === "all" ? undefined : sectorTypeFilter),
        refetchInterval: REFRESH_INTERVALS.REALTIME,
      },
    ],
  });

  const [topSignalsQuery, resonanceQuery, policiesQuery, sectorsQuery] = results;

  const isLoading = results.some((r) => r.isLoading);
  const isError = results.some((r) => r.isError);

  return {
    topSignals: topSignalsQuery.data?.items ?? [],
    tradeDate: topSignalsQuery.data?.trade_date ?? null,
    resonanceSignals: resonanceQuery.data?.items ?? [],
    recentPolicies: policiesQuery.data ?? [],
    sectors: sectorsQuery.data?.items ?? [],
    isLoading,
    isError,
  };
}
