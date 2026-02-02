"use client";

import { useDroppable } from "@dnd-kit/core";
import {
  SortableContext,
  verticalListSortingStrategy,
} from "@dnd-kit/sortable";
import { AnimatePresence } from "framer-motion";
import type { AgentSpan, AgentEvent } from "@/types/agent";
import type { StageConfig } from "./stage-utils";
import { AgentCard } from "./agent-card";
import { cn } from "@/lib/utils";

interface StageColumnProps {
  config: StageConfig;
  spans: AgentSpan[];
  spanEvents: Map<string, AgentEvent[]>;
}

export function StageColumn({ config, spans, spanEvents }: StageColumnProps) {
  const { setNodeRef, isOver } = useDroppable({ id: config.id });

  return (
    <div
      ref={setNodeRef}
      className={cn(
        "flex flex-col min-w-[220px] w-[220px] rounded-xl",
        "bg-white/[0.02] border border-white/[0.04]",
        "hover:bg-white/[0.03] hover:border-white/[0.06]",
        "transition-all duration-200",
        isOver && "border-cyan-500/30 bg-cyan-500/[0.03]"
      )}
    >
      {/* Column header */}
      <div
        className={cn(
          "flex items-center gap-2 px-3 py-2.5 rounded-t-xl",
          config.bgColor
        )}
      >
        <div className={cn("w-2 h-2 rounded-full", config.dotColor)} />
        <span className="text-xs font-medium text-white/70">
          {config.label}
        </span>
        <span
          className={cn(
            "ml-auto text-[10px] font-semibold px-1.5 py-0.5 rounded-full",
            "bg-white/[0.06] text-white/40"
          )}
        >
          {spans.length}
        </span>
      </div>

      {/* Cards area — scrollable */}
      <div className="flex-1 overflow-y-auto p-2 space-y-2 min-h-[80px]">
        <SortableContext
          items={spans.map((s) => s.id)}
          strategy={verticalListSortingStrategy}
        >
          <AnimatePresence mode="popLayout">
            {spans.map((span) => (
              <AgentCard
                key={span.id}
                span={span}
                events={spanEvents.get(span.id) ?? []}
                stageConfig={config}
              />
            ))}
          </AnimatePresence>
        </SortableContext>

        {spans.length === 0 && (
          <div className="flex items-center justify-center h-16 text-white/10 text-[10px]">
            No agents
          </div>
        )}
      </div>
    </div>
  );
}
