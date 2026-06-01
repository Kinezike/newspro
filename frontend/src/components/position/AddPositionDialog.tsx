/** 新增持仓弹窗 — 表单: ETF代码+入场价+板块 */

import { useState } from "react";
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Autocomplete,
  Box,
} from "@mui/material";
import { useQuery } from "@tanstack/react-query";
import { getSectors } from "../../api/radar";
import type { CreatePositionRequest } from "../../types/position";

interface AddPositionDialogProps {
  /** 是否打开 */
  open: boolean;
  /** 关闭回调 */
  onClose: () => void;
  /** 提交回调 */
  onSubmit: (data: CreatePositionRequest) => Promise<unknown>;
  /** 是否正在提交 */
  isSubmitting: boolean;
}

/**
 * 新增持仓弹窗组件
 * 包含 ETF 代码、ETF 名称、入场价格、关联板块四个字段
 */
function AddPositionDialog({ open, onClose, onSubmit, isSubmitting }: AddPositionDialogProps) {
  const [etfCode, setEtfCode] = useState("");
  const [etfName, setEtfName] = useState("");
  const [entryPrice, setEntryPrice] = useState("");
  const [sectorCode, setSectorCode] = useState("");

  /** 获取板块列表用于 Autocomplete */
  const { data: sectorsData } = useQuery({
    queryKey: ["sectors", "list", "all"],
    queryFn: () => getSectors(),
    enabled: open,
  });

  const sectors = sectorsData?.items ?? [];

  const handleSubmit = async () => {
    if (!etfCode || !entryPrice || !sectorCode) return;
    await onSubmit({
      etf_code: etfCode,
      etf_name: etfName || undefined,
      entry_price: parseFloat(entryPrice),
      sector_code: sectorCode,
    });
    // Reset form
    setEtfCode("");
    setEtfName("");
    setEntryPrice("");
    setSectorCode("");
    onClose();
  };

  const isValid = etfCode.trim() !== "" && entryPrice.trim() !== "" && parseFloat(entryPrice) > 0 && sectorCode !== "";

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle sx={{ fontWeight: 600 }}>新增持仓</DialogTitle>
      <DialogContent>
        <Box sx={{ display: "flex", flexDirection: "column", gap: 2.5, mt: 1 }}>
          <TextField
            label="ETF 代码"
            value={etfCode}
            onChange={(e) => setEtfCode(e.target.value)}
            placeholder="例: 515050"
            required
            fullWidth
            size="small"
          />
          <TextField
            label="ETF 名称（可选）"
            value={etfName}
            onChange={(e) => setEtfName(e.target.value)}
            placeholder="例: 5G ETF"
            fullWidth
            size="small"
          />
          <TextField
            label="入场价格"
            value={entryPrice}
            onChange={(e) => setEntryPrice(e.target.value)}
            placeholder="例: 1.235"
            type="number"
            required
            fullWidth
            size="small"
            inputProps={{ step: "0.001", min: "0" }}
          />
          <Autocomplete
            options={sectors}
            getOptionLabel={(option) => `${option.sector_name} (${option.sector_code})`}
            onChange={(_, value) => setSectorCode(value?.sector_code ?? "")}
            renderInput={(params) => (
              <TextField {...params} label="关联板块" placeholder="搜索板块..." required size="small" />
            )}
            size="small"
          />
        </Box>
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={onClose} color="inherit">
          取消
        </Button>
        <Button
          onClick={handleSubmit}
          variant="contained"
          disabled={!isValid || isSubmitting}
        >
          {isSubmitting ? "提交中..." : "确认添加"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}

export default AddPositionDialog;
