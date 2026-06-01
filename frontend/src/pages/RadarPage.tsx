/** 轮动雷达主页 — Grid布局: 排行表+热力图+政策流+Top10 */

import { Box, Typography, Grid2 as Grid } from "@mui/material";
import { useRadarData } from "../hooks/useRadarData";
import { useRadarStore } from "../stores/useRadarStore";
import SectorRankTable from "../components/radar/SectorRankTable";
import HeatMap from "../components/radar/HeatMap";
import PolicyFeed from "../components/radar/PolicyFeed";
import RotationTop10 from "../components/radar/RotationTop10";
import LoadingSpinner from "../components/common/LoadingSpinner";

/**
 * 轮动雷达页面
 * 四宫格布局展示板块轮动全貌:
 * - 左上: 板块排行表
 * - 右上: 热力图
 * - 左下: 轮动强度 Top 10
 * - 右下: 政策信号流
 */
function RadarPage() {
  const { topSignals, resonanceSignals, recentPolicies, sectors, isLoading, tradeDate } = useRadarData();
  const { selectedSectorCode, setSelectedSectorCode } = useRadarStore();

  if (isLoading) {
    return <LoadingSpinner message="正在加载轮动雷达数据..." />;
  }

  return (
    <Box sx={{ p: 3, height: "100%", display: "flex", flexDirection: "column" }}>
      {/* Header */}
      <Box sx={{ mb: 2, display: "flex", alignItems: "baseline", gap: 2 }}>
        <Typography variant="h5" sx={{ fontWeight: 700 }}>
          轮动雷达
        </Typography>
        {tradeDate && (
          <Typography variant="body2" color="text.secondary">
            交易日: {tradeDate}
          </Typography>
        )}
        {resonanceSignals.length > 0 && (
          <Typography variant="body2" sx={{ color: "success.main", fontWeight: 600 }}>
            🔥 {resonanceSignals.length} 个三维共振信号
          </Typography>
        )}
      </Box>

      {/* Main Grid */}
      <Grid container spacing={2} sx={{ flex: 1, minHeight: 0 }}>
        {/* Top Left: Rank Table */}
        <Grid size={{ xs: 12, lg: 7 }} sx={{ height: { xs: 400, lg: "50%" } }}>
          <SectorRankTable
            signals={topSignals}
            selectedCode={selectedSectorCode}
            onSelect={setSelectedSectorCode}
          />
        </Grid>

        {/* Top Right: Heat Map */}
        <Grid size={{ xs: 12, lg: 5 }} sx={{ height: { xs: 350, lg: "50%" } }}>
          <HeatMap sectors={sectors} />
        </Grid>

        {/* Bottom Left: Top 10 Bar Chart */}
        <Grid size={{ xs: 12, lg: 7 }} sx={{ height: { xs: 350, lg: "50%" } }}>
          <RotationTop10 signals={topSignals} />
        </Grid>

        {/* Bottom Right: Policy Feed */}
        <Grid size={{ xs: 12, lg: 5 }} sx={{ height: { xs: 400, lg: "50%" } }}>
          <PolicyFeed policies={recentPolicies} />
        </Grid>
      </Grid>
    </Box>
  );
}

export default RadarPage;
