/** 板块热力图 — 展示板块涨跌幅分布 */

import { Paper, Typography } from "@mui/material";
import ReactECharts from "echarts-for-react";
import type { SectorResponse } from "../../types/radar";
import { CHART_COLORS } from "../../utils/constants";

interface HeatMapProps {
  /** 板块列表 */
  sectors: SectorResponse[];
}

/**
 * 板块热力图组件
 * 使用 ECharts treemap 展示板块涨跌幅分布，颜色映射涨跌
 */
function HeatMap({ sectors }: HeatMapProps) {
  const chartData = sectors.map((sector) => ({
    name: sector.sector_name,
    value: sector.change_pct ?? 0,
    itemStyle: {
      color: getHeatColor(sector.change_pct ?? 0),
    },
  }));

  const option = {
    backgroundColor: "transparent",
    tooltip: {
      backgroundColor: "rgba(15, 20, 25, 0.95)",
      borderColor: "rgba(51, 65, 85, 0.5)",
      textStyle: { color: CHART_COLORS.TEXT },
      formatter: (params: { name: string; value: number }) => {
        const sign = params.value > 0 ? "+" : "";
        return `${params.name}<br/>涨跌幅: ${sign}${params.value.toFixed(2)}%`;
      },
    },
    series: [
      {
        type: "treemap",
        data: chartData,
        width: "100%",
        height: "100%",
        roam: false,
        nodeClick: false,
        breadcrumb: { show: false },
        label: {
          show: true,
          formatter: "{b}",
          fontSize: 11,
          color: "#f1f5f9",
        },
        itemStyle: {
          borderColor: "rgba(15, 20, 25, 0.6)",
          borderWidth: 1,
          gapWidth: 2,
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
        板块热力图
      </Typography>
      <ReactECharts option={option} style={{ height: "calc(100% - 40px)" }} />
    </Paper>
  );
}

/**
 * 根据涨跌幅返回渐变色
 * 涨: 绿色系  跌: 红色系
 */
function getHeatColor(changePct: number): string {
  if (changePct >= 5) return "#059669";
  if (changePct >= 2) return "#10b981";
  if (changePct >= 0.5) return "#34d399";
  if (changePct > -0.5) return "#475569";
  if (changePct > -2) return "#f87171";
  if (changePct > -5) return "#ef4444";
  return "#dc2626";
}

export default HeatMap;
