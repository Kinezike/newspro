/** 持仓列表 — 卡片展示当前持仓 */

import { Box, Paper, Typography, Chip, IconButton, Tooltip } from "@mui/material";
import LogoutIcon from "@mui/icons-material/Logout";
import type { PositionResponse } from "../../types/position";
import { formatPercent, formatNumber, formatDate } from "../../utils/format";

interface WatchListProps {
  /** 持仓列表 */
  positions: PositionResponse[];
  /** 平仓回调 */
  onExit: (position: PositionResponse) => void;
}

/**
 * 持仓列表组件
 * 卡片布局展示: ETF名+入场价+当前价+盈亏%+状态tag
 */
function WatchList({ positions, onExit }: WatchListProps) {
  if (positions.length === 0) {
    return (
      <Paper sx={{ p: 3, borderRadius: 3, backgroundColor: "background.paper", backdropFilter: "blur(12px)" }}>
        <Typography variant="body2" color="text.secondary" sx={{ textAlign: "center" }}>
          暂无持仓记录
        </Typography>
      </Paper>
    );
  }

  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
      {positions.map((pos) => {
        const pnl = pos.current_price && pos.entry_price > 0
          ? ((pos.current_price - pos.entry_price) / pos.entry_price) * 100
          : null;
        const pnlColor = pnl === null ? "text.secondary" : pnl >= 0 ? "success.main" : "error.main";

        return (
          <Paper
            key={pos.id}
            sx={{
              p: 2,
              borderRadius: 3,
              backgroundColor: "background.paper",
              backdropFilter: "blur(12px)",
              border: "1px solid rgba(51, 65, 85, 0.3)",
            }}
          >
            <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              {/* Left: ETF info */}
              <Box sx={{ flex: 1 }}>
                <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                  <Typography variant="body1" sx={{ fontWeight: 600 }}>
                    {pos.etf_code}
                  </Typography>
                  {pos.etf_name && (
                    <Typography variant="body2" color="text.secondary">
                      {pos.etf_name}
                    </Typography>
                  )}
                  <Chip
                    label={pos.status === "active" ? "持有中" : "已退出"}
                    size="small"
                    color={pos.status === "active" ? "primary" : "default"}
                    variant="outlined"
                  />
                </Box>
                <Box sx={{ display: "flex", gap: 3, mt: 1 }}>
                  <Box>
                    <Typography variant="caption" color="text.secondary">入场价</Typography>
                    <Typography variant="body2">{formatNumber(pos.entry_price, 3)}</Typography>
                  </Box>
                  <Box>
                    <Typography variant="caption" color="text.secondary">当前价</Typography>
                    <Typography variant="body2">{formatNumber(pos.current_price, 3)}</Typography>
                  </Box>
                  <Box>
                    <Typography variant="caption" color="text.secondary">最高价</Typography>
                    <Typography variant="body2">{formatNumber(pos.highest_price, 3)}</Typography>
                  </Box>
                  <Box>
                    <Typography variant="caption" color="text.secondary">入场日期</Typography>
                    <Typography variant="body2">{formatDate(pos.entry_date)}</Typography>
                  </Box>
                </Box>
              </Box>

              {/* Right: P&L + Actions */}
              <Box sx={{ textAlign: "right", display: "flex", alignItems: "center", gap: 2 }}>
                <Box>
                  <Typography variant="caption" color="text.secondary">盈亏</Typography>
                  <Typography variant="h6" sx={{ color: pnlColor, fontWeight: 700 }}>
                    {formatPercent(pnl)}
                  </Typography>
                </Box>
                {pos.status === "active" && (
                  <Tooltip title="平仓">
                    <IconButton
                      size="small"
                      onClick={() => onExit(pos)}
                      sx={{ color: "error.main" }}
                    >
                      <LogoutIcon />
                    </IconButton>
                  </Tooltip>
                )}
              </Box>
            </Box>

            {/* Exit info */}
            {pos.exit_reason && (
              <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: "block" }}>
                退出原因: {pos.exit_reason} · {formatDate(pos.exit_date)}
              </Typography>
            )}
          </Paper>
        );
      })}
    </Box>
  );
}

export default WatchList;
