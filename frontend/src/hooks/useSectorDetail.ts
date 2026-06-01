/** 板块详情数据 Hook — 拉取日线、资金流向、政策 */

import { useQuery } from "@tanstack/react-query";
import { getSectorDetail, getSectorDaily, getSectorFlow, getSectorPolicies, getSignalHistory } from "../api/sector";
import { REFRESH_INTERVALS } from "../utils/constants";

/**
 * 拉取板块深挖页面所需的全部详情数据
 * @param sectorCode 板块代码（为空则不请求）
 */
export function useSectorDetail(sectorCode: string | null) {
  const enabled = !!sectorCode;

  const detailQuery = useQuery({
    queryKey: ["sector", "detail", sectorCode],
    queryFn: () => getSectorDetail(sectorCode!),
    enabled,
    refetchInterval: REFRESH_INTERVALS.REALTIME,
  });

  const dailyQuery = useQuery({
    queryKey: ["sector", "daily", sectorCode],
    queryFn: () => getSectorDaily(sectorCode!),
    enabled,
  });

  const flowQuery = useQuery({
    queryKey: ["sector", "flow", sectorCode],
    queryFn: () => getSectorFlow(sectorCode!),
    enabled,
    refetchInterval: REFRESH_INTERVALS.FUND_FLOWS,
  });

  const policiesQuery = useQuery({
    queryKey: ["sector", "policies", sectorCode],
    queryFn: () => getSectorPolicies(sectorCode!),
    enabled,
  });

  const signalHistoryQuery = useQuery({
    queryKey: ["sector", "signalHistory", sectorCode],
    queryFn: () => getSignalHistory(sectorCode!, 30),
    enabled,
    refetchInterval: REFRESH_INTERVALS.SIGNALS,
  });

  const isLoading =
    detailQuery.isLoading || dailyQuery.isLoading || flowQuery.isLoading;

  return {
    sector: detailQuery.data ?? null,
    dailies: dailyQuery.data ?? [],
    flows: flowQuery.data ?? [],
    policies: policiesQuery.data ?? [],
    signalHistory: signalHistoryQuery.data ?? [],
    isLoading,
    isError: detailQuery.isError,
  };
}
