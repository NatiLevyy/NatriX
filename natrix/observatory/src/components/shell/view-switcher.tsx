"use client";

import { useRef, useEffect, useState, useCallback } from "react";
import { motion } from "framer-motion";
import { useSettingsStore } from "@/stores/settings-store";
import { cn } from "@/lib/utils";
import { LayoutGrid, GitBranch, Columns3, GanttChart } from "lucide-react";

type ViewMode = "hive" | "constellation" | "flow-board" | "timeline";

interface TabDef {
  id: ViewMode;
  label: string;
  icon: React.ReactNode;
  disabled: boolean;
}

const TABS: TabDef[] = [
  {
    id: "hive",
    label: "The Hive",
    icon: <LayoutGrid className="h-3.5 w-3.5" />,
    disabled: false,
  },
  {
    id: "constellation",
    label: "The Constellation",
    icon: <GitBranch className="h-3.5 w-3.5" />,
    disabled: false,
  },
  {
    id: "flow-board",
    label: "Flow Board",
    icon: <Columns3 className="h-3.5 w-3.5" />,
    disabled: false,
  },
  {
    id: "timeline",
    label: "Mission Timeline",
    icon: <GanttChart className="h-3.5 w-3.5" />,
    disabled: false,
  },
];

export function ViewSwitcher() {
  const viewMode = useSettingsStore((s) => s.viewMode);
  const setViewMode = useSettingsStore((s) => s.setViewMode);

  const tabRefs = useRef<Map<ViewMode, HTMLButtonElement>>(new Map());
  const containerRef = useRef<HTMLDivElement>(null);
  const [indicatorStyle, setIndicatorStyle] = useState({ left: 0, width: 0 });
  const [focusedIndex, setFocusedIndex] = useState(-1);

  // Measure the active tab for the sliding indicator
  const updateIndicator = useCallback(() => {
    const el = tabRefs.current.get(viewMode);
    const container = containerRef.current;
    if (!el || !container) return;

    const containerRect = container.getBoundingClientRect();
    const tabRect = el.getBoundingClientRect();

    setIndicatorStyle({
      left: tabRect.left - containerRect.left,
      width: tabRect.width,
    });
  }, [viewMode]);

  useEffect(() => {
    updateIndicator();
    window.addEventListener("resize", updateIndicator);
    return () => window.removeEventListener("resize", updateIndicator);
  }, [updateIndicator]);

  // Keyboard navigation
  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      const enabledTabs = TABS.filter((t) => !t.disabled);
      const currentIdx = enabledTabs.findIndex((t) => t.id === viewMode);

      if (e.key === "ArrowRight" || e.key === "ArrowDown") {
        e.preventDefault();
        const nextIdx = (currentIdx + 1) % enabledTabs.length;
        setViewMode(enabledTabs[nextIdx].id);
        setFocusedIndex(TABS.findIndex((t) => t.id === enabledTabs[nextIdx].id));
      } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
        e.preventDefault();
        const prevIdx = (currentIdx - 1 + enabledTabs.length) % enabledTabs.length;
        setViewMode(enabledTabs[prevIdx].id);
        setFocusedIndex(TABS.findIndex((t) => t.id === enabledTabs[prevIdx].id));
      }
    },
    [viewMode, setViewMode]
  );

  // Focus the focused tab
  useEffect(() => {
    if (focusedIndex >= 0) {
      const tab = TABS[focusedIndex];
      tabRefs.current.get(tab.id)?.focus();
    }
  }, [focusedIndex]);

  return (
    <div
      ref={containerRef}
      role="tablist"
      aria-label="View mode"
      onKeyDown={handleKeyDown}
      className="relative flex items-center gap-1 px-1"
    >
      {/* Sliding indicator */}
      <motion.div
        className="absolute bottom-0 h-[2px] bg-cyan-400 rounded-full"
        animate={{
          left: indicatorStyle.left,
          width: indicatorStyle.width,
        }}
        transition={{ type: "spring", stiffness: 400, damping: 30 }}
      />

      {TABS.map((tab) => {
        const isActive = viewMode === tab.id;
        return (
          <button
            key={tab.id}
            ref={(el) => {
              if (el) tabRefs.current.set(tab.id, el);
            }}
            role="tab"
            aria-selected={isActive}
            aria-disabled={tab.disabled}
            tabIndex={isActive ? 0 : -1}
            disabled={tab.disabled}
            onClick={() => {
              if (!tab.disabled) setViewMode(tab.id);
            }}
            className={cn(
              "relative flex items-center gap-1.5 px-3 py-2 text-[11px] font-medium",
              "rounded-t-md transition-colors duration-200",
              "focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-cyan-500/50",
              isActive
                ? "text-cyan-400"
                : tab.disabled
                  ? "text-white/15 cursor-not-allowed"
                  : "text-white/40 hover:text-white/60"
            )}
          >
            {tab.icon}
            <span className="hidden sm:inline">{tab.label}</span>
            {tab.disabled && (
              <span className="text-[8px] text-white/15 ml-0.5 hidden sm:inline">
                Soon
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
