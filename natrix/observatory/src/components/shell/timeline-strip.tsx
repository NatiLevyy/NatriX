"use client";

import { useMemo, useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAgentStore } from "@/stores/agent-store";
import { cn } from "@/lib/utils";
import { ChevronUp, ChevronDown, Clock } from "lucide-react";
import type { AgentSpan } from "@/types/agent";

interface TimelineStripProps {
  expanded: boolean;
  onToggle: () => void;
}

function getBarStyle(span: AgentSpan) {
  if (span.status === "error") return "timeline-strip-bar-error";
  if (span.status === "completed") return "timeline-strip-bar-completed";
  return "timeline-strip-bar-active";
}

function getBarLabel(span: AgentSpan): string {
  return `${span.agent_type} (${span.project_name})`;
}

export function TimelineStrip({ expanded, onToggle }: TimelineStripProps) {
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => setTick((t) => t + 1), 1000);
    return () => clearInterval(interval);
  }, []);

  const allSpans = useMemo(() => {
    const spans: AgentSpan[] = [];
    activeSpans.forEach((s) => spans.push(s));
    completedSpans.forEach((s) => spans.push(s));
    return spans.sort(
      (a, b) => new Date(a.started_at).getTime() - new Date(b.started_at).getTime()
    );
  }, [activeSpans, completedSpans]);

  // Calculate time range for positioning bars
  const { timeStart, timeEnd } = useMemo(() => {
    if (allSpans.length === 0) {
      const now = Date.now();
      return { timeStart: now - 60_000, timeEnd: now };
    }
    const start = Math.min(...allSpans.map((s) => new Date(s.started_at).getTime()));
    const end = Math.max(
      Date.now(),
      ...allSpans.map((s) =>
        s.ended_at ? new Date(s.ended_at).getTime() : Date.now()
      )
    );
    // Add 5% padding
    const range = end - start || 60_000;
    return { timeStart: start - range * 0.02, timeEnd: end + range * 0.03 };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [allSpans, tick]);

  const totalRange = timeEnd - timeStart || 1;

  const collapsedHeight = expanded ? 200 : 80;

  return (
    <motion.div
      animate={{ height: collapsedHeight }}
      transition={{ type: "spring", stiffness: 300, damping: 30 }}
      className={cn(
        "flex-shrink-0 border-t border-white/[0.06]",
        "glass-sidebar overflow-hidden"
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-1.5 border-b border-white/[0.04]">
        <div className="flex items-center gap-2">
          <Clock className="h-3 w-3 text-white/30" />
          <span className="text-[10px] font-medium text-white/40 font-[family-name:var(--font-jetbrains-mono)]">
            Timeline
          </span>
          <span className="text-[9px] text-white/20">
            {allSpans.length} span{allSpans.length !== 1 ? "s" : ""}
          </span>
        </div>
        <button
          onClick={onToggle}
          className="p-1 rounded hover:bg-white/5 transition-colors text-white/25 hover:text-white/50 btn-interactive"
          title={expanded ? "Collapse timeline" : "Expand timeline"}
        >
          {expanded ? (
            <ChevronDown className="h-3.5 w-3.5" />
          ) : (
            <ChevronUp className="h-3.5 w-3.5" />
          )}
        </button>
      </div>

      {/* Bars area */}
      <div className="relative flex-1 px-4 py-2 overflow-y-auto" style={{ height: collapsedHeight - 32 }}>
        {allSpans.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <span className="text-[10px] text-white/15">
              No agent activity yet
            </span>
          </div>
        ) : (
          <div className="flex flex-col gap-1">
            {allSpans.map((span) => {
              const start = new Date(span.started_at).getTime();
              const end = span.ended_at
                ? new Date(span.ended_at).getTime()
                : Date.now();
              const left = ((start - timeStart) / totalRange) * 100;
              const width = Math.max(0.5, ((end - start) / totalRange) * 100);

              return (
                <div key={span.id} className="relative h-5 flex items-center">
                  {/* Label (left-aligned) */}
                  {expanded && (
                    <span className="text-[9px] text-white/30 w-[120px] truncate flex-shrink-0 font-[family-name:var(--font-jetbrains-mono)]">
                      {getBarLabel(span)}
                    </span>
                  )}
                  {/* Bar track */}
                  <div className="flex-1 relative h-3 rounded bg-white/[0.02]">
                    <motion.div
                      className={cn("absolute top-0 h-full rounded", getBarStyle(span))}
                      initial={{ width: 0 }}
                      animate={{
                        left: `${left}%`,
                        width: `${width}%`,
                      }}
                      transition={{ type: "spring", stiffness: 200, damping: 25 }}
                      title={`${span.agent_type} - ${span.project_name}`}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </motion.div>
  );
}
