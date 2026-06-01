/** 持仓监控页面相关类型定义 */

import type { ExitSignalType, PositionStatus } from "./common";

/** 持仓响应 */
export interface PositionResponse {
  id: number;
  etf_code: string;
  etf_name: string | null;
  sector_id: number;
  entry_price: number;
  entry_date: string;
  highest_price: number | null;
  current_price: number | null;
  status: PositionStatus;
  exit_reason: string | null;
  exit_date: string | null;
  exit_signals_count: number;
}

/** 出场信号响应 */
export interface ExitSignalResponse {
  id: number;
  position_id: number;
  signal_type: ExitSignalType;
  description: string | null;
  trigger_value: number | null;
  is_triggered: boolean;
  triggered_at: string | null;
}

/** 创建持仓请求 */
export interface CreatePositionRequest {
  etf_code: string;
  etf_name?: string;
  entry_price: number;
  sector_code: string;
}

/** 平仓请求 */
export interface ExitPositionRequest {
  exit_reason: string;
}

/** 配置响应 */
export interface ConfigResponse {
  config_key: string;
  config_value: string | null;
  config_type: string;
  description: string | null;
}

/** 配置更新请求 */
export interface ConfigUpdateRequest {
  value: string;
  description?: string;
}
