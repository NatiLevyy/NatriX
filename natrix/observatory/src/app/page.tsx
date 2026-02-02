"use client";

import { KPIBar } from "@/components/shell/kpi-bar";
import { ProjectNav } from "@/components/shell/project-nav";
import { CompletedSidebar } from "@/components/shell/completed-sidebar";
import { HiveGrid } from "@/components/hive/hive-grid";

export default function Home() {
  return (
    <div className="flex flex-col h-screen bg-[#09090b] overflow-hidden">
      {/* Top: KPI Bar */}
      <KPIBar />

      {/* Main content area */}
      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Left: Project Navigator */}
        <ProjectNav />

        {/* Center: Hive Grid */}
        <div className="flex-1 overflow-auto">
          <HiveGrid />
        </div>

        {/* Right: Completed Sidebar */}
        <CompletedSidebar />
      </div>
    </div>
  );
}
