/** 政策信号流 — 时间轴展示最近政策动态 */

import { Paper, Typography, Box, Chip } from "@mui/material";
import type { PolicyResponse } from "../../types/radar";
import { formatDate } from "../../utils/format";

interface PolicyFeedProps {
  /** 政策列表 */
  policies: PolicyResponse[];
}

/** 影响级别颜色映射 */
const IMPACT_COLORS: Record<string, "error" | "warning" | "info"> = {
  high: "error",
  medium: "warning",
  low: "info",
};

/** 影响级别文案映射 */
const IMPACT_LABELS: Record<string, string> = {
  high: "重大",
  medium: "中等",
  low: "轻微",
};

/**
 * 政策信号流组件
 * 以时间轴卡片列表展示最近政策标题+来源+影响级别
 */
function PolicyFeed({ policies }: PolicyFeedProps) {
  return (
    <Paper
      sx={{
        p: 2,
        borderRadius: 3,
        backgroundColor: "background.paper",
        backdropFilter: "blur(12px)",
        height: "100%",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
        政策信号流
      </Typography>
      <Box sx={{ flex: 1, overflow: "auto" }}>
        {policies.length === 0 ? (
          <Typography variant="body2" color="text.secondary" sx={{ textAlign: "center", mt: 4 }}>
            暂无最新政策
          </Typography>
        ) : (
          policies.map((policy) => (
            <Box
              key={policy.id}
              sx={{
                mb: 1.5,
                p: 1.5,
                borderRadius: 2,
                border: "1px solid rgba(51, 65, 85, 0.3)",
                "&:hover": { backgroundColor: "rgba(51, 65, 85, 0.2)" },
              }}
            >
              <Box sx={{ display: "flex", alignItems: "flex-start", gap: 1 }}>
                <Box sx={{ flex: 1 }}>
                  <Typography
                    variant="body2"
                    sx={{
                      fontWeight: 500,
                      display: "-webkit-box",
                      WebkitLineClamp: 2,
                      WebkitBoxOrient: "vertical",
                      overflow: "hidden",
                    }}
                  >
                    {policy.title}
                  </Typography>
                  <Box sx={{ display: "flex", alignItems: "center", gap: 1, mt: 0.5 }}>
                    <Typography variant="caption" color="text.secondary">
                      {policy.source ?? "未知来源"}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {formatDate(policy.publish_time)}
                    </Typography>
                  </Box>
                </Box>
                {policy.impact_level && (
                  <Chip
                    label={IMPACT_LABELS[policy.impact_level] ?? policy.impact_level}
                    size="small"
                    color={IMPACT_COLORS[policy.impact_level] ?? "default"}
                    variant="outlined"
                  />
                )}
              </Box>
            </Box>
          ))
        )}
      </Box>
    </Paper>
  );
}

export default PolicyFeed;
