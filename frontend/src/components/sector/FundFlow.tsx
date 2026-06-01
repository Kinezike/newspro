/** 资金流入柱状图 — 净流入+主力+北向 */

import { Paper, Typography } from "@mui/material";
import ReactECharts from "echarts-for-react";
import type { FundFlowResponse } from "../../types/sector";
import { CHART_COLORS } from "../../utils/constants";

interface FundFlowProps {
  /** 资金流向数据 */
  flows: FundFlowResponse[];
}

/**
 * 资金流入柱状图组件
 * 展示净流入、主力净流入、北向资金三组柱状对比
 */
function FundFlow({ flows }: FundFlowProps) {
  if (flows.length === 0) {
    return (
      <Paper sx={{ p: 3, borderRadius: 3, backgroundColor: "background.paper", backdropFilter: "blur(12px)" }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>资金流向</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2, textAlign: "center" }}>
          暂无数据
        </Typography>
      </Paper>
    );
  }

  const dates = flows.map((f) => f.trade_date);
  const netInflow = flows.map((f) => ((f.net_inflow ?? 0) / 1e4).toFixed(2));
  const mainInflow = flows.map((f) => ((f.main_inflow ?? 0) / 1e4).toFixed(2));
  const northInflow = flows.map((f) => ((f.north_inflow ?? 0) / 1e4).toFixed(2));

  const option = {
    backgroundColor: "transparent",
    tooltip: {
      trigger: "axis",
      backgroundColor: "rgba(15, 20, 25, 0.95)",
      borderColor: "rgba(51, 65, 85, 0.5)",
      textStyle: { color: CHART_COLORS.TEXT },
      axisPointer: { type: "shadow" },
      valueFormatter: (value: number) => `${value} 万`,
    },
    legend: {
      data: ["净流入", "主力", "北向"],
      textStyle: { color: CHART_COLORS.TEXT, fontSize: 11 },
      top: 0,
      right: 10,
    },
    grid: { left: 70, right: 20, top: 40, bottom: 30 },
    xAxis: {
      type: "category",
      data: dates,
      axisLabel: { color: CHART_COLORS.TEXT, fontSize: 10, rotate: 30 },
      axisLine: { lineStyle: { color: "rgba(51, 65, 85, 0.5)" } },
    },
    yAxis: {
      type: "value",
      name: "万元",
      nameTextStyle: { color: CHART_COLORS.TEXT, fontSize: 11 },
      axisLabel: { color: CHART_COLORS.TEXT, fontSize: 11 },
      splitLine: { lineStyle: { color: "rgba(51, 65, 85, 0.3)" } },
    },
    series: [
      {
        name: "净流入",
        type: "bar",
        data: netInflow,
        itemStyle: { color: CHART_COLORS.PRIMARY, borderRadius: [2, 2, 0, 0] },
      },
      {
        name: "主力",
        type: "bar",
        data: mainInflow,
        itemStyle: { color: CHART_COLORS.SUCCESS, borderRadius: [2, 2, 0, 0] },
      },
      {
        name: "北向",
        type: "bar",
        data: northInflow,
        itemStyle: { color: CHART_COLORS.CYAN, borderRadius: [2, 2, 0, 0] },
      },
    ],
  };

  return (
    <Paper sx={{ p: 2, borderRadius: 3, backgroundColor: "background.paper", backdropFilter: "blur(12px)" }}>
      <Typography variant="h6" sx={{ mb: 1, fontWeight: 600 }}>
        资金流向
      </Typography>
      <ReactECharts option={option} style={{ height: 300 }} />
    </Paper>
  );
}

export default FundFlow;
