/** 轮动雷达状态管理 */

import { create } from "zustand";

interface RadarState {
  /** 当前板块类型过滤 ("all" | "industry" | "concept") */
  sectorTypeFilter: string;
  /** 选中的板块代码（高亮用） */
  selectedSectorCode: string | null;
  /** Top N 数量 */
  topN: number;
  /** 设置板块类型过滤 */
  setSectorTypeFilter: (filter: string) => void;
  /** 设置选中板块 */
  setSelectedSectorCode: (code: string | null) => void;
  /** 设置 Top N */
  setTopN: (n: number) => void;
}

export const useRadarStore = create<RadarState>((set) => ({
  sectorTypeFilter: "all",
  selectedSectorCode: null,
  topN: 10,
  setSectorTypeFilter: (filter) => set({ sectorTypeFilter: filter }),
  setSelectedSectorCode: (code) => set({ selectedSectorCode: code }),
  setTopN: (n) => set({ topN: n }),
}));
