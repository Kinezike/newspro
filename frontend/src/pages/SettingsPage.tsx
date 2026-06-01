/** 设置页面 — 配置表单 */

import { useEffect } from "react";
import {
  Box,
  Typography,
  Paper,
  TextField,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  CircularProgress,
} from "@mui/material";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getConfigs, updateConfig } from "../api/settings";
import { useSettingsStore } from "../stores/useSettingsStore";
import type { ConfigResponse } from "../types/position";

/**
 * 设置页面
 * 表格展示所有配置项，支持编辑值并保存
 */
function SettingsPage() {
  const queryClient = useQueryClient();
  const { configs, setConfigs, updateConfigCache, isSaving, setIsSaving } = useSettingsStore();

  const { data, isLoading } = useQuery({
    queryKey: ["configs"],
    queryFn: () => getConfigs(),
  });

  useEffect(() => {
    if (data) {
      setConfigs(data);
    }
  }, [data, setConfigs]);

  const saveMutation = useMutation({
    mutationFn: ({ key, value }: { key: string; value: string }) =>
      updateConfig(key, { value }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["configs"] });
    },
  });

  const handleSave = async (config: ConfigResponse) => {
    if (!config.config_value) return;
    setIsSaving(true);
    try {
      await saveMutation.mutateAsync({ key: config.config_key, value: config.config_value });
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" sx={{ fontWeight: 700, mb: 3 }}>
        系统设置
      </Typography>

      <Paper
        sx={{
          p: 3,
          borderRadius: 3,
          backgroundColor: "background.paper",
          backdropFilter: "blur(12px)",
        }}
      >
        {isLoading ? (
          <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}>
            <CircularProgress size={32} />
          </Box>
        ) : configs.length === 0 ? (
          <Typography variant="body2" color="text.secondary" sx={{ textAlign: "center", py: 4 }}>
            暂无配置项，系统将使用默认值
          </Typography>
        ) : (
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell sx={{ fontWeight: 600, width: "25%" }}>配置键</TableCell>
                  <TableCell sx={{ fontWeight: 600, width: "30%" }}>值</TableCell>
                  <TableCell sx={{ fontWeight: 600, width: "10%" }}>类型</TableCell>
                  <TableCell sx={{ fontWeight: 600, width: "25%" }}>说明</TableCell>
                  <TableCell sx={{ fontWeight: 600, width: "10%" }}>操作</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {configs.map((config) => (
                  <TableRow key={config.config_key}>
                    <TableCell>
                      <Typography variant="body2" sx={{ fontFamily: "monospace" }}>
                        {config.config_key}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <TextField
                        value={config.config_value ?? ""}
                        onChange={(e) => updateConfigCache(config.config_key, e.target.value)}
                        size="small"
                        fullWidth
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell>
                      <Typography variant="caption" color="text.secondary">
                        {config.config_type}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="caption" color="text.secondary">
                        {config.description ?? "--"}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Button
                        size="small"
                        variant="outlined"
                        onClick={() => handleSave(config)}
                        disabled={isSaving}
                      >
                        保存
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </Paper>
    </Box>
  );
}

export default SettingsPage;
