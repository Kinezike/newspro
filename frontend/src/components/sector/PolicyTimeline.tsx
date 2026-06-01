/** 政策时间线 — 展示板块关联政策及利好打分 */

import { Paper, Typography, Box, Chip } from "@mui/material";
import type { PolicyResponse } from "../../types/radar";
import { formatDate } from "../../utils/format";

interface PolicyTimelineProps {
  /** 政策列表 */
  policies: PolicyResponse[];
}

/** 有效期标签映射 */
const VALIDITY_LABELS: Record<string, string> = {
  short: "短期",
  medium: "中期",
  long: "长期",
};

/**
 * 政策时间线组件
 * 纵向时间线展示板块关联政策，含标题、来源、影响级别、有效期
 */
function PolicyTimeline({ policies }: PolicyTimelineProps) {
  if (policies.length === 0) {
    return (
      <Paper sx={{ p: 3, borderRadius: 3, backgroundColor: "background.paper", backdropFilter: "blur(12px)" }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>关联政策</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2, textAlign: "center" }}>
          暂无关联政策
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper
      sx={{
        p: 2,
        borderRadius: 3,
        backgroundColor: "background.paper",
        backdropFilter: "blur(12px)",
        maxHeight: 400,
        overflow: "auto",
      }}
    >
      <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
        关联政策
      </Typography>
      {policies.map((policy, index) => (
        <Box
          key={policy.id}
          sx={{
            position: "relative",
            pl: 3,
            pb: 2,
            borderLeft: index < policies.length - 1 ? "2px solid rgba(59, 130, 246, 0.3)" : "none",
            ml: 1,
          }}
        >
          {/* Timeline dot */}
          <Box
            sx={{
              position: "absolute",
              left: -5,
              top: 4,
              width: 10,
              height: 10,
              borderRadius: "50%",
              backgroundColor: "primary.main",
            }}
          />
          {/* Content */}
          <Typography variant="body2" sx={{ fontWeight: 500 }}>
            {policy.title}
          </Typography>
          <Box sx={{ display: "flex", alignItems: "center", gap: 1, mt: 0.5, flexWrap: "wrap" }}>
            <Typography variant="caption" color="text.secondary">
              {formatDate(policy.publish_time)}
            </Typography>
            {policy.source && (
              <Typography variant="caption" color="text.secondary">
                · {policy.source}
              </Typography>
            )}
            {policy.validity_period && (
              <Chip
                label={VALIDITY_LABELS[policy.validity_period] ?? policy.validity_period}
                size="small"
                variant="outlined"
                sx={{ height: 18, fontSize: 10 }}
              />
            )}
          </Box>
          {policy.content_summary && (
            <Typography
              variant="caption"
              color="text.secondary"
              sx={{ display: "block", mt: 0.5, opacity: 0.8 }}
            >
              {policy.content_summary}
            </Typography>
          )}
        </Box>
      ))}
    </Paper>
  );
}

export default PolicyTimeline;
