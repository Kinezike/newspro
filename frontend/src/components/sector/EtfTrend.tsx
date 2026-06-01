/** ETF 走势图 — K线 + 均线 + MACD 副图 */

import { Paper, Typography } from "@mui/material";
import ReactECharts from "echarts-for-react";
import type { SectorDailyResponse } from "../../types/sector";
import { CHART_COLORS } from "../../utils/constants";

interface EtfTrendProps {
  /** 日线数据 */
  dailies: SectorDailyResponse[];
  /** 板块名称 */
  sectorName: string;
}

/**
 * ETF 走势图组件
 * 主图: K线 + MA5/MA10/MA20 均线
 * 副图: MACD 柱状图 + DIF/DEA 线
 */
function EtfTrend({ dailies, sectorName }: EtfTrendProps) {
  if (dailies.length === 0) {
    return (
      <Paper sx={{ p: 3, borderRadius: 3, backgroundColor: "background.paper", backdropFilter: "blur(12px)" }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>走势图</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2, textAlign: "center" }}>
          暂无数据
        </Typography>
      </Paper>
    );
  }

  const dates = dailies.map((d) => d.trade_date);
  const klineData = dailies.map((d) => [d.open_price ?? 0, d.close_price ?? 0, d.low_price ?? 0, d.high_price ?? 0]);
  const ma5 = dailies.map((d) => d.ma5);
  const ma10 = dailies.map((d) => d.ma10);
  const ma20 = dailies.map((d) => d.ma20);
  const macdHist = dailies.map((d) => d.macd_hist ?? 0);
  const macdDif = dailies.map((d) => d.macd ?? 0);
  const macdDea = dailies.map((d) => d.macd_signal ?? 0);

  const option = {
    backgroundColor: "transparent",
    animation: false,
    tooltip: {
      trigger: "axis",
      backgroundColor: "rgba(15, 20, 25, 0.95)",
      borderColor: "rgba(51, 65, 85, 0.5)",
      textStyle: { color: CHART_COLORS.TEXT, fontSize: 12 },
    },
    axisPointer: { link: [{ xAxisIndex: "all" }] },
    grid: [
      { left: 60, right: 20, top: 30, height: "55%" },
      { left: 60, right: 20, top: "75%", height: "18%" },
    ],
    xAxis: [
      {
        type: "category",
        data: dates,
        gridIndex: 0,
        axisLabel: { show: false },
        axisLine: { lineStyle: { color: "rgba(51, 65, 85, 0.5)" } },
      },
      {
        type: "category",
        data: dates,
        gridIndex: 1,
        axisLabel: { color: CHART_COLORS.TEXT, fontSize: 10 },
        axisLine: { lineStyle: { color: "rgba(51, 65, 85, 0.5)" } },
      },
    ],
    yAxis: [
      {
        scale: true,
        gridIndex: 0,
        splitLine: { lineStyle: { color: "rgba(51, 65, 85, 0.3)" } },
        axisLabel: { color: CHART_COLORS.TEXT, fontSize: 11 },
      },
      {
        scale: true,
        gridIndex: 1,
        splitLine: { lineStyle: { color: "rgba(51, 65, 85, 0.3)" } },
        axisLabel: { color: CHART_COLORS.TEXT, fontSize: 11 },
      },
    ],
    series: [
      {
        name: "K线",
        type: "candlestick",
        data: klineData,
        xAxisIndex: 0,
        yAxisIndex: 0,
        itemStyle: {
          color: CHART_COLORS.SUCCESS,
          color0: CHART_COLORS.DANGER,
          borderColor: CHART_COLORS.SUCCESS,
          borderColor0: CHART_COLORS.DANGER,
        },
      },
      {
        name: "MA5",
        type: "line",
        data: ma5,
        xAxisIndex: 0,
        yAxisIndex: 0,
        smooth: true,
        symbol: "none",
        lineStyle: { width: 1, color: CHART_COLORS.PRIMARY },
      },
      {
        name: "MA10",
        type: "line",
        data: ma10,
        xAxisIndex: 0,
        yAxisIndex: 0,
        smooth: true,
        symbol: "none",
        lineStyle: { width: 1, color: CHART_COLORS.WARNING },
      },
      {
        name: "MA20",
        type: "line",
        data: ma20,
        xAxisIndex: 0,
        yAxisIndex: 0,
        smooth: true,
        symbol: "none",
        lineStyle: { width: 1, color: CHART_COLORS.PURPLE },
      },
      {
        name: "MACD",
        type: "bar",
        data: macdHist.map((v) => ({
          value: v,
          itemStyle: { color: v >= 0 ? CHART_COLORS.SUCCESS : CHART_COLORS.DANGER },
        })),
        xAxisIndex: 1,
        yAxisIndex: 1,
      },
      {
        name: "DIF",
        type: "line",
        data: macdDif,
        xAxisIndex: 1,
        yAxisIndex: 1,
        symbol: "none",
        lineStyle: { width: 1, color: CHART_COLORS.PRIMARY },
      },
      {
        name: "DEA",
        type: "line",
        data: macdDea,
        xAxisIndex: 1,
        yAxisIndex: 1,
        symbol: "none",
        lineStyle: { width: 1, color: CHART_COLORS.WARNING },
      },
    ],
  };

  return (
    <Paper sx={{ p: 2, borderRadius: 3, backgroundColor: "background.paper", backdropFilter: "blur(12px)" }}>
      <Typography variant="h6" sx={{ mb: 1, fontWeight: 600 }}>
        {sectorName} 走势图
      </Typography>
      <ReactECharts option={option} style={{ height: 400 }} />
    </Paper>
  );
}

export default EtfTrend;
