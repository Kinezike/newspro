/** API path constants */
export const API_PATHS = {
  HEALTH: "/health",
  SECTORS: "/sectors",
  SECTOR_DETAIL: (id: number) => `/sectors/${id}`,
  SECTOR_DAILIES: (id: number) => `/sectors/${id}/dailies`,
  FUND_FLOWS: "/fund-flows",
  POLICIES: "/policies",
  SIGNALS: "/signals",
  POSITIONS: "/positions",
  POSITION_DETAIL: (id: number) => `/positions/${id}`,
  EXIT_SIGNALS: (positionId: number) => `/positions/${positionId}/exit-signals`,
  CONFIGS: "/configs",
} as const;

/** Refresh intervals in milliseconds */
export const REFRESH_INTERVALS = {
  /** Real-time data refresh: 30 seconds */
  REALTIME: 30 * 1000,
  /** Signal data refresh: 5 minutes */
  SIGNALS: 5 * 60 * 1000,
  /** Position data refresh: 1 minute */
  POSITIONS: 60 * 1000,
  /** Fund flow refresh: 5 minutes */
  FUND_FLOWS: 5 * 60 * 1000,
} as const;

/** Chart color palette */
export const CHART_COLORS = {
  PRIMARY: "#3b82f6",
  SUCCESS: "#10b981",
  DANGER: "#ef4444",
  WARNING: "#f59e0b",
  PURPLE: "#8b5cf6",
  CYAN: "#06b6d4",
  BACKGROUND: "#0f1419",
  GRID: "#1e293b",
  TEXT: "#94a3b8",
} as const;

/** Navigation items configuration */
export const NAV_ITEMS = [
  { path: "/", label: "轮动雷达", icon: "radar" },
  { path: "/sector", label: "板块深挖", icon: "sector" },
  { path: "/position", label: "持仓监控", icon: "position" },
  { path: "/settings", label: "设置", icon: "settings" },
] as const;

/** Default pagination */
export const DEFAULT_PAGE_SIZE = 20;
export const DEFAULT_PAGE = 1;
