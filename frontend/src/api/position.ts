/** 持仓监控 API 请求 */

import apiClient from "./client";
import type {
  CreatePositionRequest,
  ExitPositionRequest,
  ExitSignalResponse,
  PositionResponse,
} from "../types/position";

/**
 * 获取持仓列表
 * @param status 可选状态过滤(active/exited)
 */
export async function getPositions(status?: string): Promise<PositionResponse[]> {
  const response = await apiClient.get<PositionResponse[]>("/positions", {
    params: status ? { status } : undefined,
  });
  return response.data;
}

/**
 * 创建新持仓
 * @param data 持仓创建数据
 */
export async function createPosition(data: CreatePositionRequest): Promise<PositionResponse> {
  const response = await apiClient.post<PositionResponse>("/positions", data);
  return response.data;
}

/**
 * 手动平仓
 * @param id 持仓 ID
 * @param data 平仓原因
 */
export async function exitPosition(id: number, data: ExitPositionRequest): Promise<PositionResponse> {
  const response = await apiClient.put<PositionResponse>(`/positions/${id}/exit`, data);
  return response.data;
}

/**
 * 获取出场信号历史
 */
export async function getExitSignals(): Promise<ExitSignalResponse[]> {
  const response = await apiClient.get<ExitSignalResponse[]>("/positions/exits");
  return response.data;
}
