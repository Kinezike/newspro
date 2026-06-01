/** 轮动雷达页面相关类型定义 */

import type { ImpactLevel, ValidityPeriod } from "./common";

/** 信号响应 */
export interface SignalResponse {
  id: number;
  sector_id: number;
  trade_date: string;
  policy_score: number | null;
  fund_score: number | null;
  tech_score: number | null;
  composite_score: number | null;
  signal_type: string | null;
  is_resonance: boolean | null;
  calculated_at: string;
  sector_code: string | null;
  sector_name: string | null;
}

/** 信号列表响应 */
export interface SignalListResponse {
  items: SignalResponse[];
  total: number;
  trade_date: string | null;
}

/** 三维共振信号响应 */
export interface ResonanceSignalResponse {
  items: SignalResponse[];
  total: number;
  description: string;
}

/** 板块响应 */
export interface SectorResponse {
  id: number;
  sector_code: string;
  sector_name: string;
  sector_type: "industry" | "concept";
  latest_price: number | null;
  change_pct: number | null;
  volume: number | null;
  turnover: number | null;
  updated_at: string;
}

/** 板块列表响应 */
export interface SectorListResponse {
  items: SectorResponse[];
  total: number;
}

/** 政策响应 */
export interface PolicyResponse {
  id: number;
  title: string;
  source: string | null;
  content_summary: string | null;
  publish_time: string | null;
  impact_level: ImpactLevel | null;
  validity_period: ValidityPeriod | null;
  analyzed_at: string | null;
}

/** 政策板块关联映射 */
export interface PolicySectorMappingResponse {
  id: number;
  sector_id: number;
  benefit_score: number | null;
  reasoning: string | null;
  sector_code: string | null;
  sector_name: string | null;
}

/** 含板块映射的政策详情响应 */
export interface PolicyWithMappingsResponse extends PolicyResponse {
  mappings: PolicySectorMappingResponse[];
}

/** 雷达数据聚合 */
export interface RadarData {
  topSignals: SignalResponse[];
  resonanceSignals: SignalResponse[];
  recentPolicies: PolicyResponse[];
  sectors: SectorResponse[];
}
