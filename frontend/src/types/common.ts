/** Generic API response wrapper */
export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T;
}

/** Paginated list response */
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

/** Pagination query parameters */
export interface PaginationParams {
  page?: number;
  page_size?: number;
}

/** Date range filter parameters */
export interface DateRangeParams {
  start_date?: string;
  end_date?: string;
}

/** Sort direction */
export type SortDirection = "asc" | "desc";

/** Sort parameters */
export interface SortParams {
  sort_by?: string;
  sort_direction?: SortDirection;
}

/** Signal type definitions */
export type SignalType = "strong_buy" | "buy" | "neutral" | "sell" | "strong_sell";

/** Position status */
export type PositionStatus = "active" | "exited";

/** Sector type */
export type SectorType = "industry" | "concept";

/** Impact level for policies */
export type ImpactLevel = "high" | "medium" | "low";

/** Validity period for policies */
export type ValidityPeriod = "short" | "medium" | "long";

/** Exit signal type */
export type ExitSignalType = "take_profit" | "stop_loss" | "reversal" | "time_stop";

/** Config value type */
export type ConfigType = "str" | "int" | "float" | "bool" | "json";
