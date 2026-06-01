/** 轮动雷达 API 请求 */

import apiClient from "./client";
import type {
  PolicyResponse,
  ResonanceSignalResponse,
  SectorListResponse,
  SignalListResponse,
} from "../types/radar";

/**
 * 获取轮动强度 Top N 信号
 * @param limit 返回条数（默认10）
 */
export async function getTopSignals(limit: number = 10): Promise<SignalListResponse> {
  const response = await apiClient.get<SignalListResponse>("/signals/top", {
    params: { limit },
  });
  return response.data;
}

/**
 * 获取三维共振信号
 */
export async function getResonanceSignals(): Promise<ResonanceSignalResponse> {
  const response = await apiClient.get<ResonanceSignalResponse>("/signals/resonance");
  return response.data;
}

/**
 * 获取最近N天政策资讯
 * @param days 回溯天数（默认7）
 */
export async function getRecentPolicies(days: number = 7): Promise<PolicyResponse[]> {
  const response = await apiClient.get<PolicyResponse[]>("/policies/recent", {
    params: { days },
  });
  return response.data;
}

/**
 * 获取全部板块列表
 * @param sectorType 可选板块类型过滤
 */
export async function getSectors(sectorType?: string): Promise<SectorListResponse> {
  const response = await apiClient.get<SectorListResponse>("/sectors", {
    params: sectorType ? { sector_type: sectorType } : undefined,
  });
  return response.data;
}
