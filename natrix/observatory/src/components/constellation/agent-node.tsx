"use client";

import { memo, useState, useEffect } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { cn } from "@/lib/utils";
import {
  Bot,
  Search,
  FileCode,
  ClipboardList,
  Cpu,
  Wrench,
} from "lucide-react";

export interface AgentNodeData {
  spanId: string;
  agentType: string;
  status: "active" | "completed" | "error";
  currentTool: string | null;
  eventCount: number;
  startedAt: string;
  projectName: string;
  onSelectAgent?: (spanId: string) => void;
  [key: string]: unknown;
}

const AGENT_ICONS: Record<string, React.ReactNode> = {
  main: <Bot className="h-3.5 w-3.5" />,
  explore: <Search className="h-3.5 w-3.5" />,
  code: <FileCode className="h-3.5 w-3.5" />,
  plan: <ClipboardList className="h-3.5 w-3.5" />,
  "general-purpose": <Cpu className="h-3.5 w-3.5" />,
};

const STATUS_COLORS: Record<string, { border: string; glow: string; dot: string; badge: string }> = {
  active: {
    border: "border-cyan-500/50",
    glow: "shadow-[0_0_24px_-4px_rgba(6,182,212,0.35)]",
    dot: "bg-cyan-400",
    badge: "bg-cyan-500/20 text-cyan-300 border-cyan-500/30",
  },
  completed: {
    border: "border-emerald-500/30",
    glow: "",
    dot: "bg-emerald-400",
    badge: "bg-emerald-500/20 text-emerald-300 border-emerald-500/30",
  },
  error: {
    border: "border-rose-500/50",
    glow: "shadow-[0_0_24px_-4px_rgba(244,63,94,0.35)]",
    dot: "bg-rose-400",
    badge: "bg-rose-500/20 text-rose-300 border-rose-500/30",
  },
};

function useElapsedTime(startedAt: string, isActive: boolean) {
  const [elapsed, setElapsed] = useState("");

  useEffect(() => {
    if (!isActive) {
      const diff = Date.now() - new Date(startedAt).getTime();
      setElapsed(formatElapsed(diff));
      return;
    }

    function tick() {
      const diff = Date.now() - new Date(startedAt).getTime();
      setElapsed(formatElapsed(diff));
    }

    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, [startedAt, isActive]);

  return elapsed;
}

function formatElapsed(ms: number): string {
  const secs = Math.floor(ms / 1000);
  if (secs < 60) return `${secs}s`;
  const mins = Math.floor(secs / 60);
  const remSecs = secs % 60;
  if (mins < 60) return `${mins}m ${remSecs}s`;
  const hrs = Math.floor(mins / 60);
  const remMins = mins % 60;
  return `${hrs}h ${remMins}m`;
}

function AgentNodeComponent({ data }: NodeProps) {
  const {
    spanId,
    agentType,
    status,
    currentTool,
    eventCount,
    startedAt,
    onSelectAgent,
  } = data as unknown as AgentNodeData;

  const isActive = status === "active";
  const isCompleted = status === "completed";
  const elapsed = useElapsedTime(startedAt, isActive);
  const colors = STATUS_COLORS[status] ?? STATUS_COLORS.active;
  const icon = AGENT_ICONS[agentType] ?? <Wrench className="h-3.5 w-3.5" />;

  return (
    <div
      onClick={() => onSelectAgent?.(spanId)}
      className={cn(
        "relative px-4 py-3 rounded-lg min-w-[170px] max-w-[220px] cursor-pointer",
        // Glassmorphism
        "bg-white/[0.04] backdrop-blur-xl",
        "border transition-all duration-300",
        colors.border,
        isActive && colors.glow,
        isActive && "constellation-node-glow",
        isCompleted && "opacity-55",
        "hover:bg-white/[0.07] hover:scale-[1.02]"
      )}
    >
      {/* Top row: badge + status dot */}
      <div className="flex items-center justify-between mb-2">
        <div
          className={cn(
            "flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-medium",
            "border",
            colors.badge
          )}
        >
          {icon}
          <span className="uppercase tracking-wider">{agentType}</span>
        </div>
        <div className="relative flex items-center justify-center w-3 h-3">
          <div
            className={cn(
              "w-2 h-2 rounded-full",
              colors.dot,
              isActive && "animate-pulse"
            )}
          />
          {isActive && (
            <div
              className={cn(
                "absolute inset-0 rounded-full",
                colors.dot,
                "opacity-30 animate-ping"
              )}
            />
          )}
        </div>
      </div>

      {/* Current tool */}
      {currentTool && (
        <div className="flex items-center gap-1.5 mb-1.5">
          <Wrench className="h-3 w-3 text-white/30" />
          <span className="text-[11px] text-cyan-300/80 font-[family-name:var(--font-jetbrains-mono)] truncate">
            {currentTool}
          </span>
        </div>
      )}

      {/* Stats row */}
      <div className="flex items-center justify-between text-[10px] text-white/40 font-[family-name:var(--font-jetbrains-mono)]">
        <span>{eventCount} events</span>
        <span>{elapsed}</span>
      </div>

      {/* Handles */}
      <Handle
        type="target"
        position={Position.Top}
        className="!w-2 !h-2 !bg-white/20 !border-white/10"
      />
      <Handle
        type="source"
        position={Position.Bottom}
        className="!w-2 !h-2 !bg-white/20 !border-white/10"
      />
    </div>
  );
}

export const AgentNode = memo(AgentNodeComponent);
