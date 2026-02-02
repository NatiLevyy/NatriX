"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAgentStore } from "@/stores/agent-store";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";
import {
  CheckCircle2,
  XCircle,
  ChevronRight,
  ChevronDown,
  Trash2,
  PanelRightClose,
  PanelRightOpen,
} from "lucide-react";
import type { AgentSpan } from "@/types/agent";

function getRelativeTime(iso: string): string {
  const now = Date.now();
  const then = new Date(iso).getTime();
  const diff = Math.max(0, Math.floor((now - then) / 1000));

  if (diff < 10) return "just now";
  if (diff < 60) return `${diff}s ago`;
  const mins = Math.floor(diff / 60);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  return `${hrs}h ago`;
}

function CompletedItem({ span }: { span: AgentSpan }) {
  const [expanded, setExpanded] = useState(false);
  const isError = span.status === "error";
  const events = useAgentStore((s) => s.spanEvents.get(span.id) ?? []);

  return (
    <motion.div
      layoutId={`completed-${span.id}`}
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 20 }}
      className={cn(
        "rounded-lg border p-2.5 cursor-pointer transition-colors",
        "hover:bg-white/[0.03]",
        isError
          ? "border-rose-500/15 bg-rose-950/10"
          : "border-emerald-500/10 bg-emerald-950/5"
      )}
      onClick={() => setExpanded(!expanded)}
    >
      <div className="flex items-start gap-2">
        {isError ? (
          <XCircle className="h-3.5 w-3.5 text-rose-400 mt-0.5 flex-shrink-0" />
        ) : (
          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 mt-0.5 flex-shrink-0" />
        )}

        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-1">
            <span className="text-xs text-white/70 truncate font-medium">
              {span.project_name}
            </span>
            <span className="text-[10px] text-white/30 flex-shrink-0">
              {span.ended_at ? getRelativeTime(span.ended_at) : ""}
            </span>
          </div>

          <div className="flex items-center gap-1.5 mt-1">
            <Badge
              variant="outline"
              className="text-[9px] px-1 py-0 h-auto border-white/10 text-white/40"
            >
              {span.agent_type}
            </Badge>
            <span className="text-[9px] text-white/25">
              {span.total_events} events
            </span>
          </div>
        </div>

        {expanded ? (
          <ChevronDown className="h-3 w-3 text-white/20 mt-0.5" />
        ) : (
          <ChevronRight className="h-3 w-3 text-white/20 mt-0.5" />
        )}
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="overflow-hidden"
          >
            <div className="mt-2 pt-2 border-t border-white/5 space-y-1">
              {events.slice(-5).map((evt) => (
                <div
                  key={evt.event_id}
                  className="flex items-center gap-1.5 text-[10px]"
                >
                  <span
                    className={cn(
                      "w-1.5 h-1.5 rounded-full flex-shrink-0",
                      evt.status === "success"
                        ? "bg-emerald-500"
                        : evt.status === "error"
                          ? "bg-rose-500"
                          : "bg-amber-500"
                    )}
                  />
                  <span className="text-cyan-400/60 truncate">
                    {evt.tool_name}
                  </span>
                  {evt.duration_ms && (
                    <span className="text-white/20 ml-auto flex-shrink-0">
                      {evt.duration_ms}ms
                    </span>
                  )}
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}

export function CompletedSidebar() {
  const [collapsed, setCollapsed] = useState(false);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const clearCompleted = useAgentStore((s) => s.clearCompleted);

  if (collapsed) {
    return (
      <motion.div
        initial={{ width: 36, opacity: 0 }}
        animate={{ width: 36, opacity: 1 }}
        exit={{ width: 0, opacity: 0 }}
        className="flex flex-col items-center py-3 px-1 border-l border-white/[0.05] glass-sidebar"
      >
        <button
          onClick={() => setCollapsed(false)}
          className="p-1.5 rounded-md hover:bg-white/5 transition-colors text-white/30 hover:text-white/60 btn-interactive"
          title="Show completed"
        >
          <PanelRightOpen className="h-4 w-4" />
        </button>
        {completedSpans.length > 0 && (
          <span className="text-[10px] text-white/30 mt-2">
            {completedSpans.length}
          </span>
        )}
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ width: 0, opacity: 0 }}
      animate={{ width: 280, opacity: 1 }}
      exit={{ width: 0, opacity: 0 }}
      transition={{ type: "spring", stiffness: 300, damping: 30 }}
      className="flex-shrink-0 border-l border-white/[0.05] glass-sidebar flex flex-col overflow-hidden"
    >
      {/* Header */}
      <div className="flex items-center justify-between px-3 py-2.5 border-b border-white/[0.05]">
        <div className="flex items-center gap-2">
          <h3 className="text-xs font-medium text-white/50 font-[family-name:var(--font-jetbrains-mono)]">
            Completed
          </h3>
          {completedSpans.length > 0 && (
            <span className="text-[10px] text-white/20 bg-white/5 px-1.5 py-0.5 rounded-full">
              {completedSpans.length}
            </span>
          )}
        </div>
        <div className="flex items-center gap-1">
          {completedSpans.length > 0 && (
            <button
              onClick={clearCompleted}
              className="p-1 rounded hover:bg-white/5 transition-colors text-white/20 hover:text-white/50 btn-interactive"
              title="Clear completed"
            >
              <Trash2 className="h-3 w-3" />
            </button>
          )}
          <button
            onClick={() => setCollapsed(true)}
            className="p-1 rounded hover:bg-white/5 transition-colors text-white/20 hover:text-white/50 btn-interactive"
            title="Collapse sidebar"
          >
            <PanelRightClose className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {/* Completed list */}
      <ScrollArea className="flex-1">
        <div className="p-2 space-y-2">
          <AnimatePresence mode="popLayout">
            {completedSpans.map((span) => (
              <CompletedItem key={span.id} span={span} />
            ))}
          </AnimatePresence>

          {completedSpans.length === 0 && (
            <p className="text-[11px] text-white/20 text-center py-8 px-4">
              Completed agent sessions will appear here
            </p>
          )}
        </div>
      </ScrollArea>
    </motion.div>
  );
}
