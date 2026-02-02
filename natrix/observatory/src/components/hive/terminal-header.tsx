"use client";

import { useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import type { AgentSpan } from "@/types/agent";
import { Minus, Maximize2 } from "lucide-react";

const STATUS_COLORS: Record<string, string> = {
  active: "bg-cyan-500",
  completed: "bg-emerald-500",
  error: "bg-rose-500",
};

const AGENT_TYPE_COLORS: Record<string, string> = {
  main: "bg-cyan-500/20 text-cyan-400 border-cyan-500/30",
  explore: "bg-violet-500/20 text-violet-400 border-violet-500/30",
  plan: "bg-amber-500/20 text-amber-400 border-amber-500/30",
  code: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
  "general-purpose": "bg-blue-500/20 text-blue-400 border-blue-500/30",
  bash: "bg-orange-500/20 text-orange-400 border-orange-500/30",
};

function getElapsedTime(startedAt: string): string {
  const start = new Date(startedAt).getTime();
  const now = Date.now();
  const elapsed = Math.max(0, Math.floor((now - start) / 1000));

  if (elapsed < 60) return `${elapsed}s`;
  const mins = Math.floor(elapsed / 60);
  const secs = elapsed % 60;
  if (mins < 60) return `${mins}m ${secs}s`;
  const hrs = Math.floor(mins / 60);
  return `${hrs}h ${mins % 60}m`;
}

interface TerminalHeaderProps {
  span: AgentSpan;
  isMinimized: boolean;
  onToggleMinimize: () => void;
}

export function TerminalHeader({
  span,
  isMinimized,
  onToggleMinimize,
}: TerminalHeaderProps) {
  const [elapsed, setElapsed] = useState(getElapsedTime(span.started_at));

  useEffect(() => {
    if (span.status !== "active") return;
    const interval = setInterval(() => {
      setElapsed(getElapsedTime(span.started_at));
    }, 1000);
    return () => clearInterval(interval);
  }, [span.started_at, span.status]);

  const typeColor =
    AGENT_TYPE_COLORS[span.agent_type] ?? AGENT_TYPE_COLORS["general-purpose"];

  return (
    <div
      className={cn(
        "flex items-center justify-between px-3 py-2 rounded-t-lg",
        "bg-gradient-to-r from-[#1a1a2e]/80 to-[#16213e]/80",
        "border-b border-white/5 backdrop-blur-sm",
        "font-[family-name:var(--font-jetbrains-mono)]"
      )}
    >
      {/* Left: status dot + agent type */}
      <div className="flex items-center gap-2.5 min-w-0">
        <div className="relative flex-shrink-0">
          <div
            className={cn(
              "h-2.5 w-2.5 rounded-full",
              STATUS_COLORS[span.status] ?? STATUS_COLORS.active
            )}
          />
          {span.status === "active" && (
            <div
              className={cn(
                "absolute inset-0 h-2.5 w-2.5 rounded-full animate-ping",
                STATUS_COLORS.active,
                "opacity-40"
              )}
            />
          )}
        </div>
        <Badge
          variant="outline"
          className={cn("text-[10px] px-1.5 py-0 border", typeColor)}
        >
          {span.agent_type}
        </Badge>
      </div>

      {/* Center: project name */}
      <div className="flex-1 text-center truncate mx-2">
        <span className="text-xs text-white/70 truncate">
          {span.project_name}
        </span>
      </div>

      {/* Right: event count, elapsed, controls */}
      <div className="flex items-center gap-3 flex-shrink-0">
        <span className="text-[10px] text-white/40">
          {span.total_events} events
        </span>
        <span className="text-[10px] text-cyan-400/70 tabular-nums">
          {elapsed}
        </span>
        <button
          onClick={onToggleMinimize}
          className="p-0.5 rounded hover:bg-white/10 transition-colors text-white/40 hover:text-white/70"
        >
          {isMinimized ? (
            <Maximize2 className="h-3 w-3" />
          ) : (
            <Minus className="h-3 w-3" />
          )}
        </button>
      </div>
    </div>
  );
}
