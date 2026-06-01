/** 板块深挖页面相关类型定义 */

/** 板块日线数据 */
export interface SectorDailyResponse {
  id: number;
  sector_id: number;
  trade_date: string;
  open_price: number | null;
  close_price: number | null;
  high_price: number | null;
  low_price: number | null;
  volume: number | null;
  turnover: number | null;
  change_pct: number | null;
  ma5: number | null;
  ma10: number | null;
  ma20: number | null;
  macd: number | null;
  macd_signal: number | null;
  macd_hist: number | null;
}

/** 资金流向响应 */
export interface FundFlowResponse {
  id: number;
  sector_id: number;
  trade_date: string;
  net_inflow: number | null;
  main_inflow: number | null;
  north_inflow: number | null;
  margin_balance: number | null;
  etf_share_change: number | null;
  consecutive_inflow_days: number | null;
}

/** 板块详情聚合数据 */
export interface SectorDetailData {
  dailies: SectorDailyResponse[];
  flows: FundFlowResponse[];
}
