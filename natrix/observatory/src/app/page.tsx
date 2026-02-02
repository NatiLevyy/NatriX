"use client";

import { KPIBar } from "@/components/shell/kpi-bar";
import { ProjectNav } from "@/components/shell/project-nav";
import { CompletedSidebar } from "@/components/shell/completed-sidebar";
import { ViewSwitcher } from "@/components/shell/view-switcher";
import { HiveGrid } from "@/components/hive/hive-grid";
import { ConstellationCanvas } from "@/components/constellation/constellation-canvas";
import { useSettingsStore } from "@/stores/settings-store";
import { cn } from "@/lib/utils";

function PlaceholderView({ title }: { title: string }) {
  return (
    <div className="flex items-center justify-center h-full">
      <div className="flex flex-col items-center gap-3 text-white/20">
        <div className="w-14 h-14 rounded-xl bg-white/[0.03] border border-white/[0.06] flex items-center justify-center text-2xl">
          &middot;&middot;&middot;
        </div>
        <div className="text-center">
          <p className="text-sm font-medium text-white/30">{title}</p>
          <p className="text-xs text-white/15 mt-1">Coming soon</p>
        </div>
      </div>
    </div>
  );
}

export default function Home() {
  const viewMode = useSettingsStore((s) => s.viewMode);

  const isHive = viewMode === "hive";
  const isConstellation = viewMode === "constellation";

  return (
    <div className="flex flex-col h-screen bg-[#09090b] overflow-hidden">
      {/* Top: KPI Bar + View Switcher */}
      <KPIBar />
      <div className="flex items-center px-4 border-b border-white/[0.04] bg-[#0a0a1a]/60">
        <ViewSwitcher />
      </div>

      {/* Main content area */}
      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Left: Project Navigator */}
        <ProjectNav />

        {/* Center: Active view */}
        <div className="flex-1 min-h-0 overflow-hidden relative">
          {/* Hive: kept mounted, toggled with CSS to preserve terminal state */}
          <div
            className={cn(
              "absolute inset-0 overflow-auto",
              isHive ? "block" : "hidden"
            )}
          >
            <HiveGrid />
          </div>

          {/* Constellation */}
          <div
            className={cn(
              "absolute inset-0",
              isConstellation ? "block" : "hidden"
            )}
          >
            <ConstellationCanvas />
          </div>

          {/* Placeholders for future views */}
          {viewMode === "flow-board" && (
            <PlaceholderView title="Flow Board" />
          )}
          {viewMode === "timeline" && (
            <PlaceholderView title="Mission Timeline" />
          )}
        </div>

        {/* Right: Completed Sidebar (only on Hive view) */}
        {isHive && <CompletedSidebar />}
      </div>
    </div>
  );
}
