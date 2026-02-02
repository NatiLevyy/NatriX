"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { KPIBar } from "@/components/shell/kpi-bar";
import { ProjectNav } from "@/components/shell/project-nav";
import { CompletedSidebar } from "@/components/shell/completed-sidebar";
import { ViewSwitcher } from "@/components/shell/view-switcher";
import { TimelineStrip } from "@/components/shell/timeline-strip";
import { HiveGrid } from "@/components/hive/hive-grid";
import { ConstellationCanvas } from "@/components/constellation/constellation-canvas";
import { FlowBoard } from "@/components/flow-board/flow-board";
import { TimelineView } from "@/components/timeline/timeline-view";
import { useSettingsStore } from "@/stores/settings-store";
import { cn } from "@/lib/utils";

export default function Home() {
  const viewMode = useSettingsStore((s) => s.viewMode);
  const [timelineExpanded, setTimelineExpanded] = useState(false);

  const isHive = viewMode === "hive";
  const isConstellation = viewMode === "constellation";
  const isFlowBoard = viewMode === "flow-board";
  const isTimeline = viewMode === "timeline";

  return (
    <div className="flex flex-col h-screen overflow-hidden mission-control-bg">
      {/* Noise texture overlay */}
      <div className="noise-overlay" />

      {/* Top: KPI Bar (glassmorphism) */}
      <KPIBar />

      {/* View Switcher bar */}
      <div className="flex items-center px-4 border-b border-white/[0.04] bg-[#0a0a1a]/40 backdrop-blur-sm">
        <ViewSwitcher />
      </div>

      {/* Main content area */}
      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Left: Project Navigator (glassmorphism) */}
        <ProjectNav />

        {/* Center: Active view -- all kept mounted with CSS display toggle to preserve state */}
        <div className="flex-1 min-h-0 overflow-hidden relative">
          {/* The Hive */}
          <div
            className={cn(
              "absolute inset-0 overflow-auto",
              isHive ? "block" : "hidden"
            )}
          >
            <HiveGrid />
          </div>

          {/* The Constellation */}
          <div
            className={cn(
              "absolute inset-0",
              isConstellation ? "block" : "hidden"
            )}
          >
            <ConstellationCanvas />
          </div>

          {/* Flow Board */}
          <div
            className={cn(
              "absolute inset-0",
              isFlowBoard ? "block" : "hidden"
            )}
          >
            <FlowBoard />
          </div>

          {/* Mission Timeline */}
          <div
            className={cn(
              "absolute inset-0",
              isTimeline ? "block" : "hidden"
            )}
          >
            <TimelineView />
          </div>
        </div>

        {/* Right: Completed Sidebar (only on Hive view) */}
        <AnimatePresence>
          {isHive && <CompletedSidebar />}
        </AnimatePresence>
      </div>

      {/* Bottom: Timeline Strip (always visible, collapsible) */}
      <TimelineStrip
        expanded={timelineExpanded}
        onToggle={() => setTimelineExpanded((v) => !v)}
      />
    </div>
  );
}
