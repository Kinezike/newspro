/** 出场信号面板 — 展示触发的各类出场信号 */

import { Paper, Typography, Box, Chip } from "@mui/material";
import type { ExitSignalResponse } from "../../types/position";
import { formatDate } from "../../utils/format";

interface ExitSignalPanelProps {
  /** 出场信号列表 */
  signals: ExitSignalResponse[];
}

/** 信号类型配色 */
const SIGNAL_TYPE_CONFIG: Record<string, { label: string; color: "success" | "error" | "warning" | "default" }> = {
  take_profit: { label: "跟踪止盈", color: "success" },
  stop_loss: { label: "固定止损", color: "error" },
  reversal: { label: "信号反转", color: "warning" },
  time_stop: { label: "时间止损", color: "default" },
};

/**
 * 出场信号面板组件
 * 展示已触发的出场信号历史，按类型用 Chip 颜色区分
 */
function ExitSignalPanel({ signals }: ExitSignalPanelProps) {
  return (
    <Paper
      sx={{
        p: 2,
        borderRadius: 3,
        backgroundColor: "background.paper",
        backdropFilter: "blur(12px)",
      }}
    >
      <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
        出场信号记录
      </Typography>
      {signals.length === 0 ? (
        <Typography variant="body2" color="text.secondary" sx={{ textAlign: "center", py: 3 }}>
          暂无出场信号
        </Typography>
      ) : (
        <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
          {signals.map((signal) => {
            const config = SIGNAL_TYPE_CONFIG[signal.signal_type] ?? { label: signal.signal_type, color: "default" as const };
            return (
              <Box
                key={signal.id}
                sx={{
                  p: 1.5,
                  borderRadius: 2,
                  border: "1px solid rgba(51, 65, 85, 0.3)",
                }}
              >
                <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                  <Chip
                    label={config.label}
                    size="small"
                    color={config.color}
                    variant="filled"
                  />
                  <Typography variant="caption" color="text.secondary">
                    持仓 #{signal.position_id}
                  </Typography>
                  <Typography variant="caption" color="text.secondary" sx={{ ml: "auto" }}>
                    {formatDate(signal.triggered_at, true)}
                  </Typography>
                </Box>
                {signal.description && (
                  <Typography variant="caption" color="text.secondary" sx={{ display: "block", mt: 0.5 }}>
                    {signal.description}
                  </Typography>
                )}
              </Box>
            );
          })}
        </Box>
      )}
    </Paper>
  );
}

export default ExitSignalPanel;
