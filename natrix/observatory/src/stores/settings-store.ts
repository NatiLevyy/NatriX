import { create } from "zustand";

interface SettingsState {
  theme: "dark" | "light";
  language: "en" | "he";
  projectFilter: string | null;
  viewMode: "hive" | "constellation" | "flow-board" | "timeline";
  setTheme: (theme: "dark" | "light") => void;
  setLanguage: (lang: "en" | "he") => void;
  setProjectFilter: (project: string | null) => void;
  setViewMode: (view: "hive" | "constellation" | "flow-board" | "timeline") => void;
}

export const useSettingsStore = create<SettingsState>((set) => ({
  theme: "dark",
  language: "en",
  projectFilter: null,
  viewMode: "hive",
  setTheme: (theme) => set({ theme }),
  setLanguage: (language) => set({ language }),
  setProjectFilter: (projectFilter) => set({ projectFilter }),
  setViewMode: (viewMode) => set({ viewMode }),
}));
