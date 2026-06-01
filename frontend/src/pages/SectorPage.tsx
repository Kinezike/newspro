/** 板块深挖页面 — 选择板块后展示走势+资金+政策时间线 */

import { useState } from "react";
import { Box, Typography, Grid2 as Grid, Autocomplete, TextField, Paper, Chip } from "@mui/material";
import { useQuery } from "@tanstack/react-query";
import { getSectors } from "../api/radar";
import { useSectorDetail } from "../hooks/useSectorDetail";
import EtfTrend from "../components/sector/EtfTrend";
import FundFlow from "../components/sector/FundFlow";
import PolicyTimeline from "../components/sector/PolicyTimeline";
import LoadingSpinner from "../components/common/LoadingSpinner";
import { formatPercent, formatAmount } from "../utils/format";

/**
 * 板块深挖页面
 * 顶部: 板块选择器
 * 内容: ETF走势K线图 + 资金流向柱状图 + 政策时间线
 */
function SectorPage() {
  const [selectedCode, setSelectedCode] = useState<string | null>(null);

  /** 获取板块列表用于选择器 */
  const { data: sectorsData } = useQuery({
    queryKey: ["sectors", "list", "all"],
    queryFn: () => getSectors(),
  });
  const sectors = sectorsData?.items ?? [];

  /** 获取选中板块的详情数据 */
  const { sector, dailies, flows, policies, isLoading } = useSectorDetail(selectedCode);

  return (
    <Box sx={{ p: 3, height: "100%", display: "flex", flexDirection: "column" }}>
      {/* Header with sector selector */}
      <Box sx={{ mb: 3, display: "flex", alignItems: "center", gap: 2 }}>
        <Typography variant="h5" sx={{ fontWeight: 700 }}>
          板块深挖
        </Typography>
        <Autocomplete
          options={sectors}
          getOptionLabel={(option) => `${option.sector_name} (${option.sector_code})`}
          onChange={(_, value) => setSelectedCode(value?.sector_code ?? null)}
          renderInput={(params) => (
            <TextField {...params} placeholder="选择板块..." size="small" />
          )}
          sx={{ width: 300 }}
          size="small"
        />
      </Box>

      {/* No selection state */}
      {!selectedCode && (
        <Paper
          sx={{
            p: 6,
            borderRadius: 3,
            backgroundColor: "background.paper",
            backdropFilter: "blur(12px)",
            textAlign: "center",
          }}
        >
          <Typography variant="body1" color="text.secondary">
            请选择一个板块开始分析
          </Typography>
        </Paper>
      )}

      {/* Loading state */}
      {selectedCode && isLoading && <LoadingSpinner message="正在加载板块数据..." />}

      {/* Sector detail */}
      {selectedCode && sector && !isLoading && (
        <Box sx={{ flex: 1, overflow: "auto" }}>
          {/* Sector overview card */}
          <Paper
            sx={{
              p: 2,
              mb: 2,
              borderRadius: 3,
              backgroundColor: "background.paper",
              backdropFilter: "blur(12px)",
              display: "flex",
              alignItems: "center",
              gap: 3,
            }}
          >
            <Box>
              <Typography variant="h6" sx={{ fontWeight: 700 }}>
                {sector.sector_name}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {sector.sector_code} · {sector.sector_type === "industry" ? "行业板块" : "概念板块"}
              </Typography>
            </Box>
            <Chip
              label={formatPercent(sector.change_pct)}
              color={sector.change_pct && sector.change_pct >= 0 ? "success" : "error"}
              variant="filled"
              size="small"
            />
            <Box>
              <Typography variant="caption" color="text.secondary">成交额</Typography>
              <Typography variant="body2">{formatAmount(sector.turnover)}</Typography>
            </Box>
          </Paper>

          {/* Charts grid */}
          <Grid container spacing={2}>
            {/* K-line chart */}
            <Grid size={{ xs: 12 }}>
              <EtfTrend dailies={dailies} sectorName={sector.sector_name} />
            </Grid>

            {/* Fund flow */}
            <Grid size={{ xs: 12, md: 7 }}>
              <FundFlow flows={flows} />
            </Grid>

            {/* Policy timeline */}
            <Grid size={{ xs: 12, md: 5 }}>
              <PolicyTimeline policies={policies} />
            </Grid>
          </Grid>
        </Box>
      )}
    </Box>
  );
}

export default SectorPage;
