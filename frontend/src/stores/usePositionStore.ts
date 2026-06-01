/** 持仓监控状态管理 */

import { create } from "zustand";
import type { PositionStatus } from "../types/common";

interface PositionState {
  /** 当前筛选状态 */
  statusFilter: PositionStatus | "all";
  /** 是否显示新增持仓弹窗 */
  showAddDialog: boolean;
  /** 设置状态筛选 */
  setStatusFilter: (filter: PositionStatus | "all") => void;
  /** 打开新增持仓弹窗 */
  openAddDialog: () => void;
  /** 关闭新增持仓弹窗 */
  closeAddDialog: () => void;
}

export const usePositionStore = create<PositionState>((set) => ({
  statusFilter: "active",
  showAddDialog: false,
  setStatusFilter: (filter) => set({ statusFilter: filter }),
  openAddDialog: () => set({ showAddDialog: true }),
  closeAddDialog: () => set({ showAddDialog: false }),
}));
