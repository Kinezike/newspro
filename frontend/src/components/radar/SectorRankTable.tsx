/** 板块排行表 — 展示板块轮动信号排名 */

import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  Chip,
} from "@mui/material";
import type { SignalResponse } from "../../types/radar";
import { formatNumber } from "../../utils/format";

interface SectorRankTableProps {
  /** 信号列表 */
  signals: SignalResponse[];
  /** 选中板块代码 */
  selectedCode: string | null;
  /** 选中事件 */
  onSelect: (code: string) => void;
}

/**
 * 板块排行表组件
 * 展示列: 排名/板块/涨跌幅/综合分/政策分/资金分/技术分/是否共振
 */
function SectorRankTable({ signals, selectedCode, onSelect }: SectorRankTableProps) {
  return (
    <Paper
      sx={{
        p: 2,
        borderRadius: 3,
        backgroundColor: "background.paper",
        backdropFilter: "blur(12px)",
        height: "100%",
        overflow: "hidden",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
        板块轮动排行
      </Typography>
      <TableContainer sx={{ flex: 1, overflow: "auto" }}>
        <Table size="small" stickyHeader>
          <TableHead>
            <TableRow>
              <TableCell sx={{ fontWeight: 600, width: 40 }}>#</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>板块</TableCell>
              <TableCell align="right" sx={{ fontWeight: 600 }}>综合</TableCell>
              <TableCell align="right" sx={{ fontWeight: 600 }}>政策</TableCell>
              <TableCell align="right" sx={{ fontWeight: 600 }}>资金</TableCell>
              <TableCell align="right" sx={{ fontWeight: 600 }}>技术</TableCell>
              <TableCell align="center" sx={{ fontWeight: 600 }}>共振</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {signals.map((signal, index) => (
              <TableRow
                key={signal.id}
                hover
                selected={signal.sector_code === selectedCode}
                onClick={() => signal.sector_code && onSelect(signal.sector_code)}
                sx={{ cursor: "pointer" }}
              >
                <TableCell>
                  <Typography
                    variant="body2"
                    sx={{
                      fontWeight: 700,
                      color: index < 3 ? "primary.main" : "text.secondary",
                    }}
                  >
                    {index + 1}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" sx={{ fontWeight: 500 }}>
                    {signal.sector_name ?? "--"}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography
                    variant="body2"
                    sx={{ fontWeight: 700, color: "primary.main" }}
                  >
                    {formatNumber(signal.composite_score, 1)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="body2" color="text.secondary">
                    {formatNumber(signal.policy_score, 0)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="body2" color="text.secondary">
                    {formatNumber(signal.fund_score, 0)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="body2" color="text.secondary">
                    {formatNumber(signal.tech_score, 0)}
                  </Typography>
                </TableCell>
                <TableCell align="center">
                  {signal.is_resonance ? (
                    <Chip label="共振" size="small" color="success" variant="outlined" />
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      --
                    </Typography>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
}

export default SectorRankTable;
