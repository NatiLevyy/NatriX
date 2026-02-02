"use client";

import { useState, useCallback, useMemo } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAgentStore } from "@/stores/agent-store";
import { useSettingsStore } from "@/stores/settings-store";
import { TerminalHeader } from "./terminal-header";
import { AgentTerminal } from "./agent-terminal";
import { TerminalOverlay } from "./terminal-overlay";
import { EmptyState } from "./empty-state";
import { cn } from "@/lib/utils";
import type { AgentSpan } from "@/types/agent";

export function HiveGrid() {
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const projectFilter = useSettingsStore((s) => s.projectFilter);
  const [minimizedSpans, setMinimizedSpans] = useState<Set<string>>(new Set());

  const filteredSpans = useMemo(() => {
    const spans: AgentSpan[] = [];
    activeSpans.forEach((span) => {
      if (!projectFilter || span.project_name === projectFilter) {
        spans.push(span);
      }
    });
    // Sort by started_at, oldest first
    return spans.sort(
      (a, b) =>
        new Date(a.started_at).getTime() - new Date(b.started_at).getTime()
    );
  }, [activeSpans, projectFilter]);

  const toggleMinimize = useCallback((spanId: string) => {
    setMinimizedSpans((prev) => {
      const next = new Set(prev);
      if (next.has(spanId)) {
        next.delete(spanId);
      } else {
        next.add(spanId);
      }
      return next;
    });
  }, []);

  if (filteredSpans.length === 0) {
    return <EmptyState />;
  }

  return (
    <div
      className={cn(
        "grid gap-3 p-4 flex-1 auto-rows-min content-start hive-bg",
        "grid-cols-1 md:grid-cols-1 lg:grid-cols-2 2xl:grid-cols-3"
      )}
      style={{
        gridTemplateColumns: `repeat(auto-fill, minmax(min(400px, 100%), 1fr))`,
      }}
    >
      <AnimatePresence mode="popLayout">
        {filteredSpans.map((span) => {
          const isMinimized = minimizedSpans.has(span.id);
          return (
            <motion.div
              key={span.id}
              layout
              layoutId={`terminal-${span.id}`}
              initial={{ opacity: 0, scale: 0.95, y: 12 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: -12 }}
              transition={{
                layout: { type: "spring", stiffness: 300, damping: 30 },
                opacity: { duration: 0.2 },
                scale: { type: "spring", stiffness: 400, damping: 25 },
              }}
              className={cn(
                "relative flex flex-col rounded-lg overflow-hidden",
                "border border-white/[0.06]",
                "bg-[#0c0c1d]/60 backdrop-blur-xl",
                "shadow-[0_0_30px_-5px_rgba(6,182,212,0.08)]",
                "hover:border-white/[0.1] hover:shadow-[0_0_40px_-5px_rgba(6,182,212,0.12)]",
                "transition-all duration-300",
                isMinimized ? "h-auto" : "min-h-[280px] max-h-[500px]"
              )}
            >
              <TerminalHeader
                span={span}
                isMinimized={isMinimized}
                onToggleMinimize={() => toggleMinimize(span.id)}
              />
              <AgentTerminal span={span} isMinimized={isMinimized} />

              {/* Completion/error overlay */}
              <AnimatePresence>
                {(span.status === "completed" || span.status === "error") && (
                  <TerminalOverlay span={span} />
                )}
              </AnimatePresence>
            </motion.div>
          );
        })}
      </AnimatePresence>
    </div>
  );
}
