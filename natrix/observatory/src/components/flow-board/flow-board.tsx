"use client";

import { useState, useEffect, useMemo, useCallback } from "react";
import {
  DndContext,
  DragOverlay,
  PointerSensor,
  useSensor,
  useSensors,
  type DragStartEvent,
  type DragEndEvent,
} from "@dnd-kit/core";
import { LayoutTemplate } from "lucide-react";
import { useAgentStore } from "@/stores/agent-store";
import { StageColumn } from "./stage-column";
import {
  STAGES,
  detectStage,
  getLastEventTime,
  type Stage,
} from "./stage-utils";
import type { AgentSpan } from "@/types/agent";

export function FlowBoard() {
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const spanEvents = useAgentStore((s) => s.spanEvents);
  const [tick, setTick] = useState(0);
  const [activeId, setActiveId] = useState<string | null>(null);

  // Tick every second for "awaiting" detection
  useEffect(() => {
    const interval = setInterval(() => setTick((t) => t + 1), 1000);
    return () => clearInterval(interval);
  }, []);

  // Combine all spans (active + recently completed)
  const allSpans = useMemo(() => {
    const spans: AgentSpan[] = [];
    activeSpans.forEach((span) => spans.push(span));
    completedSpans.forEach((span) => spans.push(span));
    return spans;
  }, [activeSpans, completedSpans]);

  // Group spans by stage
  const grouped = useMemo(() => {
    const groups: Record<Stage, AgentSpan[]> = {
      queued: [],
      working: [],
      awaiting: [],
      completed: [],
      failed: [],
    };

    for (const span of allSpans) {
      const events = spanEvents.get(span.id) ?? [];
      const lastTime = getLastEventTime(events);
      const stage = detectStage(span, lastTime);
      groups[stage].push(span);
    }

    return groups;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [allSpans, spanEvents, tick]);

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 8 } })
  );

  const handleDragStart = useCallback((event: DragStartEvent) => {
    setActiveId(String(event.active.id));
  }, []);

  const handleDragEnd = useCallback((_event: DragEndEvent) => {
    setActiveId(null);
    // Manual override drag is a nice-to-have; stage detection is auto
  }, []);

  const isEmpty = allSpans.length === 0;

  return (
    <div className="flex flex-col h-full">
      {isEmpty ? (
        <div className="flex-1 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3 text-white/20">
            <LayoutTemplate className="h-10 w-10" />
            <p className="text-sm font-medium text-white/30">Flow Board</p>
            <p className="text-xs text-white/15">
              Agent cards will appear here when agents are active
            </p>
          </div>
        </div>
      ) : (
        <DndContext
          sensors={sensors}
          onDragStart={handleDragStart}
          onDragEnd={handleDragEnd}
        >
          <div className="flex-1 overflow-x-auto overflow-y-hidden p-4">
            <div className="flex gap-3 h-full min-w-max">
              {STAGES.map((stage) => (
                <StageColumn
                  key={stage.id}
                  config={stage}
                  spans={grouped[stage.id]}
                  spanEvents={spanEvents}
                />
              ))}
            </div>
          </div>

          <DragOverlay>
            {activeId ? (
              <div className="rounded-lg border border-cyan-500/30 bg-[#0a0a1a]/90 backdrop-blur-sm p-3 shadow-xl text-xs text-white/60">
                Moving agent...
              </div>
            ) : null}
          </DragOverlay>
        </DndContext>
      )}
    </div>
  );
}
