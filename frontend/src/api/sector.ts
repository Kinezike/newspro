/** 板块深挖 API 请求 */

import apiClient from "./client";
import type { SectorResponse, PolicyResponse, SignalResponse } from "../types/radar";
import type { SectorDailyResponse, FundFlowResponse } from "../types/sector";

/**
 * 获取板块详情
 * @param code 板块代码
 */
export async function getSectorDetail(code: string): Promise<SectorResponse> {
  const response = await apiClient.get<SectorResponse>(`/sectors/${code}`);
  return response.data;
}

/**
 * 获取板块日线数据
 * @param code 板块代码
 * @param startDate 起始日期
 * @param endDate 结束日期
 */
export async function getSectorDaily(
  code: string,
  startDate?: string,
  endDate?: string
): Promise<SectorDailyResponse[]> {
  const response = await apiClient.get<SectorDailyResponse[]>(`/sectors/${code}/daily`, {
    params: { start_date: startDate, end_date: endDate },
  });
  return response.data;
}

/**
 * 获取板块资金流向数据
 * @param code 板块代码
 * @param startDate 起始日期
 * @param endDate 结束日期
 */
export async function getSectorFlow(
  code: string,
  startDate?: string,
  endDate?: string
): Promise<FundFlowResponse[]> {
  const response = await apiClient.get<FundFlowResponse[]>(`/sectors/${code}/flow`, {
    params: { start_date: startDate, end_date: endDate },
  });
  return response.data;
}

/**
 * 获取板块关联政策
 * @param code 板块代码
 */
export async function getSectorPolicies(code: string): Promise<PolicyResponse[]> {
  const response = await apiClient.get<PolicyResponse[]>(`/policies/sector/${code}`);
  return response.data;
}

/**
 * 获取板块信号历史
 * @param sectorCode 板块代码
 * @param days 回溯天数
 */
export async function getSignalHistory(
  sectorCode: string,
  days: number = 30
): Promise<SignalResponse[]> {
  const response = await apiClient.get<SignalResponse[]>(`/signals/${sectorCode}/history`, {
    params: { days },
  });
  return response.data;
}
