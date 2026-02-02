"use client";

import { useState, useEffect, useMemo, useRef, useCallback } from "react";
import { Gantt, ViewMode, type Task } from "gantt-task-react";
import "gantt-task-react/dist/index.css";
import { useAgentStore } from "@/stores/agent-store";
import { buildTaskList } from "./timeline-utils";
import { Playhead } from "./playhead";
import type { AgentSpan } from "@/types/agent";
import { cn } from "@/lib/utils";
import { GanttChart, ZoomIn, ZoomOut } from "lucide-react";

const VIEW_MODES: { mode: ViewMode; label: string }[] = [
  { mode: ViewMode.Hour, label: "Hour" },
  { mode: ViewMode.Day, label: "Day" },
];

/** Custom tooltip for hovering over tasks */
function TaskTooltip({
  task,
}: {
  task: Task;
  fontSize: string;
  fontFamily: string;
}) {
  const isProject = task.type === "project";
  const duration = Math.round(
    (task.end.getTime() - task.start.getTime()) / 1000
  );
  const durationStr =
    duration < 60
      ? `${duration}s`
      : duration < 3600
        ? `${Math.floor(duration / 60)}m ${duration % 60}s`
        : `${Math.floor(duration / 3600)}h ${Math.floor((duration % 3600) / 60)}m`;

  return (
    <div className="rounded-lg border border-white/[0.08] bg-[#0c0c1d]/95 backdrop-blur-md p-3 shadow-xl text-white min-w-[180px]">
      <p className="text-xs font-semibold text-white/90 mb-1.5 truncate">
        {task.name}
      </p>
      <div className="space-y-1 text-[10px] text-white/50">
        <div className="flex justify-between">
          <span>Type</span>
          <span className="text-white/70">{isProject ? "Project" : "Agent"}</span>
        </div>
        <div className="flex justify-between">
          <span>Duration</span>
          <span className="text-white/70">{durationStr}</span>
        </div>
        <div className="flex justify-between">
          <span>Progress</span>
          <span className="text-white/70">{task.progress}%</span>
        </div>
        <div className="flex justify-between">
          <span>Start</span>
          <span className="text-white/70">
            {task.start.toLocaleTimeString()}
          </span>
        </div>
        <div className="flex justify-between">
          <span>End</span>
          <span className="text-white/70">
            {task.end.toLocaleTimeString()}
          </span>
        </div>
      </div>
    </div>
  );
}

export function TimelineView() {
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const [viewMode, setViewMode] = useState(ViewMode.Hour);
  const [tick, setTick] = useState(0);
  const containerRef = useRef<HTMLDivElement>(null);

  // Tick every second to grow active bars
  useEffect(() => {
    const interval = setInterval(() => setTick((t) => t + 1), 1000);
    return () => clearInterval(interval);
  }, []);

  // Combine all spans
  const allSpans = useMemo(() => {
    const spans: AgentSpan[] = [];
    activeSpans.forEach((span) => spans.push(span));
    completedSpans.forEach((span) => spans.push(span));
    return spans;
  }, [activeSpans, completedSpans]);

  // Build gantt task list — recalculated every tick for live bars
  const tasks = useMemo(() => {
    return buildTaskList(allSpans);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [allSpans, tick]);

  const handleExpanderClick = useCallback((task: Task) => {
    // Toggle project expand/collapse — we'd need local state for this
    // For now, noop
    void task;
  }, []);

  const isEmpty = tasks.length === 0;

  return (
    <div className="flex flex-col h-full">
      {/* Toolbar */}
      <div className="flex items-center gap-2 px-4 py-2 border-b border-white/[0.04]">
        <span className="text-[10px] font-medium text-white/30 uppercase tracking-wider mr-2">
          Zoom
        </span>
        {VIEW_MODES.map(({ mode, label }) => (
          <button
            key={mode}
            onClick={() => setViewMode(mode)}
            className={cn(
              "flex items-center gap-1 px-2 py-1 rounded text-[10px] font-medium transition-colors",
              viewMode === mode
                ? "bg-cyan-500/15 text-cyan-400"
                : "text-white/30 hover:text-white/50 hover:bg-white/[0.04]"
            )}
          >
            {mode === ViewMode.Hour ? (
              <ZoomIn className="h-3 w-3" />
            ) : (
              <ZoomOut className="h-3 w-3" />
            )}
            {label}
          </button>
        ))}
      </div>

      {isEmpty ? (
        <div className="flex-1 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3 text-white/20">
            <GanttChart className="h-10 w-10" />
            <p className="text-sm font-medium text-white/30">
              Mission Timeline
            </p>
            <p className="text-xs text-white/15">
              Execution bars will appear here when agents are active
            </p>
          </div>
        </div>
      ) : (
        <div
          ref={containerRef}
          className="flex-1 overflow-auto relative gantt-dark-theme"
        >
          <Playhead containerRef={containerRef} />
          <Gantt
            tasks={tasks}
            viewMode={viewMode}
            onExpanderClick={handleExpanderClick}
            listCellWidth=""
            columnWidth={viewMode === ViewMode.Hour ? 60 : 200}
            rowHeight={40}
            headerHeight={44}
            barCornerRadius={4}
            barFill={70}
            fontSize="11px"
            fontFamily="var(--font-inter), system-ui, sans-serif"
            todayColor="rgba(6, 182, 212, 0.08)"
            arrowColor="rgba(255, 255, 255, 0.15)"
            arrowIndent={16}
            projectBackgroundColor="#1e3a5f"
            projectProgressColor="#2563eb"
            projectBackgroundSelectedColor="#1e3a5f"
            projectProgressSelectedColor="#3b82f6"
            barBackgroundColor="#164e63"
            barProgressColor="#06b6d4"
            barBackgroundSelectedColor="#155e75"
            barProgressSelectedColor="#22d3ee"
            TooltipContent={TaskTooltip}
          />
        </div>
      )}
    </div>
  );
}
