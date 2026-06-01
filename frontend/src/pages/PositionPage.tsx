/** 持仓监控页面 — 自选列表+出场信号面板 */

import { Box, Typography, Grid2 as Grid, Button, ToggleButtonGroup, ToggleButton } from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import { usePositionMonitor } from "../hooks/usePositionMonitor";
import { usePositionStore } from "../stores/usePositionStore";
import WatchList from "../components/position/WatchList";
import ExitSignalPanel from "../components/position/ExitSignalPanel";
import AddPositionDialog from "../components/position/AddPositionDialog";
import LoadingSpinner from "../components/common/LoadingSpinner";
import type { PositionResponse } from "../types/position";

/**
 * 持仓监控页面
 * 左侧: 持仓卡片列表（含状态筛选）
 * 右侧: 出场信号面板
 */
function PositionPage() {
  const { positions, exitSignals, isLoading, createPosition, exitPosition, isCreating } =
    usePositionMonitor();
  const { statusFilter, setStatusFilter, showAddDialog, openAddDialog, closeAddDialog } =
    usePositionStore();

  const handleExit = async (position: PositionResponse) => {
    if (window.confirm(`确定要平仓 ${position.etf_code} 吗？`)) {
      await exitPosition({ id: position.id, data: { exit_reason: "manual" } });
    }
  };

  if (isLoading) {
    return <LoadingSpinner message="正在加载持仓数据..." />;
  }

  return (
    <Box sx={{ p: 3, height: "100%", display: "flex", flexDirection: "column" }}>
      {/* Header */}
      <Box sx={{ mb: 2, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
          <Typography variant="h5" sx={{ fontWeight: 700 }}>
            持仓监控
          </Typography>
          <ToggleButtonGroup
            value={statusFilter}
            exclusive
            onChange={(_, value) => value && setStatusFilter(value)}
            size="small"
          >
            <ToggleButton value="active">持有中</ToggleButton>
            <ToggleButton value="exited">已退出</ToggleButton>
            <ToggleButton value="all">全部</ToggleButton>
          </ToggleButtonGroup>
        </Box>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={openAddDialog}
          size="small"
        >
          新增持仓
        </Button>
      </Box>

      {/* Main content */}
      <Grid container spacing={2} sx={{ flex: 1, minHeight: 0 }}>
        {/* Left: Watch List */}
        <Grid size={{ xs: 12, lg: 8 }} sx={{ overflow: "auto", maxHeight: "calc(100vh - 140px)" }}>
          <WatchList positions={positions} onExit={handleExit} />
        </Grid>

        {/* Right: Exit Signal Panel */}
        <Grid size={{ xs: 12, lg: 4 }} sx={{ overflow: "auto", maxHeight: "calc(100vh - 140px)" }}>
          <ExitSignalPanel signals={exitSignals} />
        </Grid>
      </Grid>

      {/* Add Position Dialog */}
      <AddPositionDialog
        open={showAddDialog}
        onClose={closeAddDialog}
        onSubmit={createPosition}
        isSubmitting={isCreating}
      />
    </Box>
  );
}

export default PositionPage;
