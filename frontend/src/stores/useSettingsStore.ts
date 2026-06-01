/** 设置页面状态管理 */

import { create } from "zustand";
import type { ConfigResponse } from "../types/position";

interface SettingsState {
  /** 配置缓存 */
  configs: ConfigResponse[];
  /** 是否正在保存 */
  isSaving: boolean;
  /** 设置配置缓存 */
  setConfigs: (configs: ConfigResponse[]) => void;
  /** 更新单个配置缓存 */
  updateConfigCache: (key: string, value: string) => void;
  /** 设置保存状态 */
  setIsSaving: (saving: boolean) => void;
}

export const useSettingsStore = create<SettingsState>((set) => ({
  configs: [],
  isSaving: false,
  setConfigs: (configs) => set({ configs }),
  updateConfigCache: (key, value) =>
    set((state) => ({
      configs: state.configs.map((c) =>
        c.config_key === key ? { ...c, config_value: value } : c
      ),
    })),
  setIsSaving: (saving) => set({ isSaving: saving }),
}));
