"use client";

import { useAgentStore } from "@/stores/agent-store";
import { ConnectionStatus } from "./connection-status";
import { cn } from "@/lib/utils";
import { Activity, Zap, AlertTriangle, FolderOpen } from "lucide-react";

interface KPICardProps {
  label: string;
  value: number;
  icon: React.ReactNode;
  accent?: string;
  pulse?: boolean;
}

function KPICard({ label, value, icon, accent, pulse }: KPICardProps) {
  return (
    <div
      className={cn(
        "flex items-center gap-3 px-4 py-2 rounded-lg",
        "bg-white/[0.03] border border-white/[0.06]",
        "backdrop-blur-sm transition-all duration-300",
        "hover:bg-white/[0.05] hover:border-white/[0.1]"
      )}
    >
      <div className="relative">
        <div className={cn("text-white/40", accent)}>{icon}</div>
        {pulse && value > 0 && (
          <div
            className={cn(
              "absolute -top-0.5 -right-0.5 w-2 h-2 rounded-full",
              accent?.includes("cyan") ? "bg-cyan-400" : "bg-white/40"
            )}
            style={{
              animation: "pulse-green 2s ease-in-out infinite",
            }}
          />
        )}
      </div>
      <div className="flex flex-col">
        <span
          className={cn(
            "text-lg font-semibold tabular-nums leading-none",
            "font-[family-name:var(--font-jetbrains-mono)]",
            accent ?? "text-white/80"
          )}
        >
          {value}
        </span>
        <span className="text-[10px] text-white/30 mt-0.5">{label}</span>
      </div>
    </div>
  );
}

export function KPIBar() {
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const activeProjects = useAgentStore((s) => s.activeProjects);
  const totalEventsToday = useAgentStore((s) => s.totalEventsToday);
  const totalErrors = useAgentStore((s) => s.totalErrors);

  const activeCount = activeSpans.size;
  const projectCount = activeProjects.size;

  return (
    <div
      className={cn(
        "flex items-center justify-between px-4 py-2.5",
        "border-b border-white/5",
        "bg-[#0a0a1a]/80 backdrop-blur-xl"
      )}
    >
      {/* Left: Logo + Title */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-md bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
            <span className="text-[10px] font-bold text-white">N</span>
          </div>
          <h1 className="text-sm font-semibold text-white/80 font-[family-name:var(--font-jetbrains-mono)]">
            Observatory
          </h1>
        </div>
        <div className="w-px h-5 bg-white/10" />
        <ConnectionStatus />
      </div>

      {/* Center: KPI Cards */}
      <div className="flex items-center gap-3">
        <KPICard
          label="Active Agents"
          value={activeCount}
          icon={<Activity className="h-4 w-4" />}
          accent="text-cyan-400"
          pulse={true}
        />
        <KPICard
          label="Events Today"
          value={totalEventsToday}
          icon={<Zap className="h-4 w-4" />}
          accent="text-amber-400"
        />
        <KPICard
          label="Errors"
          value={totalErrors}
          icon={<AlertTriangle className="h-4 w-4" />}
          accent={totalErrors > 0 ? "text-rose-400" : "text-white/40"}
        />
        <KPICard
          label="Projects"
          value={projectCount}
          icon={<FolderOpen className="h-4 w-4" />}
          accent="text-emerald-400"
        />
      </div>

      {/* Right: spacer for balance */}
      <div className="w-[180px]" />
    </div>
  );
}
