/** 轮动强度 Top10 条形图 */

import { Paper, Typography } from "@mui/material";
import ReactECharts from "echarts-for-react";
import type { SignalResponse } from "../../types/radar";
import { CHART_COLORS } from "../../utils/constants";

interface RotationTop10Props {
  /** 信号列表 */
  signals: SignalResponse[];
}

/**
 * 轮动强度 Top10 横向条形图
 * 使用 ECharts bar 展示综合得分排名
 */
function RotationTop10({ signals }: RotationTop10Props) {
  // Reverse for bottom-to-top display
  const displaySignals = [...signals].reverse();
  const names = displaySignals.map((s) => s.sector_name ?? `#${s.sector_id}`);
  const scores = displaySignals.map((s) => s.composite_score ?? 0);

  const option = {
    backgroundColor: "transparent",
    grid: {
      left: 90,
      right: 20,
      top: 10,
      bottom: 20,
    },
    tooltip: {
      backgroundColor: "rgba(15, 20, 25, 0.95)",
      borderColor: "rgba(51, 65, 85, 0.5)",
      textStyle: { color: CHART_COLORS.TEXT },
      trigger: "axis",
      axisPointer: { type: "shadow" },
    },
    xAxis: {
      type: "value",
      max: 100,
      axisLabel: { color: CHART_COLORS.TEXT, fontSize: 11 },
      splitLine: { lineStyle: { color: "rgba(51, 65, 85, 0.3)" } },
    },
    yAxis: {
      type: "category",
      data: names,
      axisLabel: {
        color: CHART_COLORS.TEXT,
        fontSize: 11,
        width: 80,
        overflow: "truncate",
      },
      axisLine: { show: false },
      axisTick: { show: false },
    },
    series: [
      {
        type: "bar",
        data: scores.map((score) => ({
          value: score,
          itemStyle: {
            color: score >= 70 ? CHART_COLORS.SUCCESS : score >= 50 ? CHART_COLORS.PRIMARY : CHART_COLORS.TEXT,
            borderRadius: [0, 4, 4, 0],
          },
        })),
        barWidth: "60%",
        label: {
          show: true,
          position: "right",
          color: CHART_COLORS.TEXT,
          fontSize: 11,
          formatter: "{c}",
        },
      },
    ],
  };

  return (
    <Paper
      sx={{
        p: 2,
        borderRadius: 3,
        backgroundColor: "background.paper",
        backdropFilter: "blur(12px)",
        height: "100%",
      }}
    >
      <Typography variant="h6" sx={{ mb: 1, fontWeight: 600 }}>
        轮动强度 Top 10
      </Typography>
      <ReactECharts option={option} style={{ height: "calc(100% - 40px)" }} />
    </Paper>
  );
}

export default RotationTop10;
