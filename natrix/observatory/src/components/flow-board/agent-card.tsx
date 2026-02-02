"use client";

import { motion } from "framer-motion";
import { useSortable } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import type { AgentSpan, AgentEvent } from "@/types/agent";
import type { StageConfig } from "./stage-utils";
import { getLastToolName, getElapsedTime } from "./stage-utils";
import { cn } from "@/lib/utils";
import { Clock, Wrench, Activity, Hash } from "lucide-react";
import { useMemo } from "react";

interface AgentCardProps {
  span: AgentSpan;
  events: AgentEvent[];
  stageConfig: StageConfig;
}

/** Mini sparkline of event frequency over last 30s (6 buckets of 5s each) */
function MiniSparkline({ events }: { events: AgentEvent[] }) {
  const buckets = useMemo(() => {
    const now = Date.now();
    const result = [0, 0, 0, 0, 0, 0];
    for (const ev of events) {
      const ago = (now - new Date(ev.timestamp).getTime()) / 1000;
      if (ago > 30) continue;
      const bucket = Math.min(5, Math.floor(ago / 5));
      result[5 - bucket]++;
    }
    return result;
  }, [events]);

  const max = Math.max(1, ...buckets);

  return (
    <div className="flex items-end gap-[2px] h-3">
      {buckets.map((count, i) => (
        <div
          key={i}
          className="w-[3px] rounded-full bg-cyan-400/60"
          style={{ height: `${Math.max(15, (count / max) * 100)}%` }}
        />
      ))}
    </div>
  );
}

export function AgentCard({ span, events, stageConfig }: AgentCardProps) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: span.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
  };

  const lastTool = getLastToolName(events);
  const elapsed = getElapsedTime(span.started_at, span.ended_at);

  // Project color — deterministic from project name
  const projectHue = useMemo(() => {
    let hash = 0;
    for (let i = 0; i < span.project_name.length; i++) {
      hash = span.project_name.charCodeAt(i) + ((hash << 5) - hash);
    }
    return Math.abs(hash) % 360;
  }, [span.project_name]);

  return (
    <motion.div
      layoutId={span.id}
      ref={setNodeRef}
      style={style}
      {...attributes}
      {...listeners}
      className={cn(
        "rounded-lg border p-3 cursor-grab",
        "bg-white/[0.03] backdrop-blur-sm",
        "hover:bg-white/[0.06] hover:shadow-[0_4px_20px_rgba(0,0,0,0.3)] hover:-translate-y-0.5",
        "transition-all duration-150",
        stageConfig.borderColor,
        isDragging && "opacity-60 z-50 shadow-xl"
      )}
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      transition={{ type: "spring", stiffness: 400, damping: 30 }}
    >
      {/* Project badge + Agent type */}
      <div className="flex items-center justify-between mb-2">
        <span
          className="text-[9px] font-semibold uppercase tracking-wide px-1.5 py-0.5 rounded-full"
          style={{
            backgroundColor: `hsla(${projectHue}, 60%, 40%, 0.2)`,
            color: `hsl(${projectHue}, 70%, 70%)`,
          }}
        >
          {span.project_name}
        </span>
        <MiniSparkline events={events} />
      </div>

      {/* Agent type */}
      <p className="text-xs font-medium text-white/80 mb-2 truncate">
        {span.agent_type}
      </p>

      {/* Meta grid */}
      <div className="grid grid-cols-2 gap-x-3 gap-y-1 text-[10px] text-white/40">
        {lastTool && (
          <div className="flex items-center gap-1 truncate">
            <Wrench className="h-2.5 w-2.5 shrink-0" />
            <span className="truncate">{lastTool}</span>
          </div>
        )}
        <div className="flex items-center gap-1">
          <Hash className="h-2.5 w-2.5 shrink-0" />
          <span>{span.total_events}</span>
        </div>
        <div className="flex items-center gap-1">
          <Clock className="h-2.5 w-2.5 shrink-0" />
          <span>{elapsed}</span>
        </div>
        <div className="flex items-center gap-1">
          <Activity className="h-2.5 w-2.5 shrink-0" />
          <span>{events.length}</span>
        </div>
      </div>
    </motion.div>
  );
}
