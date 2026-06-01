/** 设置 API 请求 */

import apiClient from "./client";
import type { ConfigResponse, ConfigUpdateRequest } from "../types/position";

/**
 * 获取所有配置项
 */
export async function getConfigs(): Promise<ConfigResponse[]> {
  const response = await apiClient.get<ConfigResponse[]>("/config");
  return response.data;
}

/**
 * 更新配置项
 * @param key 配置键名
 * @param data 配置更新数据
 */
export async function updateConfig(key: string, data: ConfigUpdateRequest): Promise<ConfigResponse> {
  const response = await apiClient.put<ConfigResponse>(`/config/${key}`, data);
  return response.data;
}
