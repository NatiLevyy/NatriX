"use client";

import { useEffect, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { X, Clock, Zap, AlertTriangle, Wrench } from "lucide-react";
import { useAgentStore } from "@/stores/agent-store";
import { cn } from "@/lib/utils";
import type { AgentSpan, AgentEvent } from "@/types/agent";

interface AgentDetailPanelProps {
  spanId: string | null;
  onClose: () => void;
}

function formatTime(iso: string): string {
  try {
    return new Date(iso).toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
  } catch {
    return "??:??:??";
  }
}

function formatDuration(startedAt: string, endedAt: string | null): string {
  const start = new Date(startedAt).getTime();
  const end = endedAt ? new Date(endedAt).getTime() : Date.now();
  const secs = Math.floor((end - start) / 1000);
  if (secs < 60) return `${secs}s`;
  const mins = Math.floor(secs / 60);
  const rem = secs % 60;
  if (mins < 60) return `${mins}m ${rem}s`;
  const hrs = Math.floor(mins / 60);
  return `${hrs}h ${mins % 60}m`;
}

function summarize(text: string, maxLen: number): string {
  if (!text) return "";
  try {
    const parsed = JSON.parse(text);
    if (typeof parsed === "string") {
      return parsed.length > maxLen ? parsed.slice(0, maxLen - 3) + "..." : parsed;
    }
  } catch {
    // not JSON
  }
  const clean = text.replace(/[\r\n]+/g, " ").trim();
  return clean.length > maxLen ? clean.slice(0, maxLen - 3) + "..." : clean;
}

function EventLine({ event }: { event: AgentEvent }) {
  const statusColor =
    event.status === "error"
      ? "text-rose-400"
      : event.status === "success"
        ? "text-emerald-400"
        : "text-amber-400";

  return (
    <div className="px-3 py-1.5 border-b border-white/[0.04] hover:bg-white/[0.02] transition-colors">
      <div className="flex items-center gap-2 text-[11px]">
        <span className="text-white/30 font-[family-name:var(--font-jetbrains-mono)]">
          {formatTime(event.timestamp)}
        </span>
        <span className="text-cyan-400 font-medium">{event.tool_name}</span>
        <span className={cn("ml-auto uppercase text-[9px] font-semibold tracking-wider", statusColor)}>
          {event.status}
        </span>
        {event.duration_ms != null && (
          <span className="text-white/20 text-[10px] font-[family-name:var(--font-jetbrains-mono)]">
            {event.duration_ms}ms
          </span>
        )}
      </div>
      {event.tool_input && (
        <div className="text-[10px] text-amber-300/50 mt-0.5 truncate font-[family-name:var(--font-jetbrains-mono)]">
          {summarize(event.tool_input, 100)}
        </div>
      )}
    </div>
  );
}

export function AgentDetailPanel({ spanId, onClose }: AgentDetailPanelProps) {
  const panelRef = useRef<HTMLDivElement>(null);
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const spanEvents = useAgentStore((s) => s.spanEvents);

  // Find span from active or completed
  let span: AgentSpan | undefined;
  if (spanId) {
    span = activeSpans.get(spanId) ?? completedSpans.find((s) => s.id === spanId);
  }

  const events = spanId ? (spanEvents.get(spanId) ?? []) : [];
  const lastEvents = events.slice(-20);

  // Click outside
  const handleClickOutside = useCallback(
    (e: MouseEvent) => {
      if (panelRef.current && !panelRef.current.contains(e.target as Node)) {
        onClose();
      }
    },
    [onClose]
  );

  useEffect(() => {
    if (!spanId) return;
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [spanId, handleClickOutside]);

  // Escape key
  useEffect(() => {
    function handleKey(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
    }
    if (spanId) {
      document.addEventListener("keydown", handleKey);
      return () => document.removeEventListener("keydown", handleKey);
    }
  }, [spanId, onClose]);

  const errorCount = events.filter((e) => e.status === "error").length;

  return (
    <AnimatePresence>
      {spanId && span && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40"
          />

          {/* Panel */}
          <motion.div
            ref={panelRef}
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", stiffness: 300, damping: 30 }}
            className={cn(
              "fixed top-0 right-0 h-full w-[420px] max-w-[90vw] z-50",
              "bg-[#0c0c1d]/95 backdrop-blur-2xl",
              "border-l border-white/[0.08]",
              "flex flex-col shadow-2xl"
            )}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-5 py-4 border-b border-white/[0.06]">
              <div className="flex flex-col">
                <div className="flex items-center gap-2">
                  <span
                    className={cn(
                      "px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider border",
                      span.status === "active"
                        ? "bg-cyan-500/20 text-cyan-300 border-cyan-500/30"
                        : span.status === "completed"
                          ? "bg-emerald-500/20 text-emerald-300 border-emerald-500/30"
                          : "bg-rose-500/20 text-rose-300 border-rose-500/30"
                    )}
                  >
                    {span.agent_type}
                  </span>
                  <span
                    className={cn(
                      "w-2 h-2 rounded-full",
                      span.status === "active"
                        ? "bg-cyan-400 animate-pulse"
                        : span.status === "completed"
                          ? "bg-emerald-400"
                          : "bg-rose-400"
                    )}
                  />
                </div>
                <span className="text-xs text-white/40 mt-1">{span.project_name}</span>
              </div>
              <button
                onClick={onClose}
                className="p-1.5 rounded-md hover:bg-white/[0.06] text-white/40 hover:text-white/70 transition-colors"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-3 px-5 py-3 border-b border-white/[0.06]">
              <div className="flex items-center gap-2">
                <Clock className="h-3.5 w-3.5 text-white/30" />
                <div className="flex flex-col">
                  <span className="text-xs font-semibold text-white/70 font-[family-name:var(--font-jetbrains-mono)]">
                    {formatDuration(span.started_at, span.ended_at)}
                  </span>
                  <span className="text-[9px] text-white/30">Duration</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Zap className="h-3.5 w-3.5 text-white/30" />
                <div className="flex flex-col">
                  <span className="text-xs font-semibold text-white/70 font-[family-name:var(--font-jetbrains-mono)]">
                    {span.total_events}
                  </span>
                  <span className="text-[9px] text-white/30">Events</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-3.5 w-3.5 text-white/30" />
                <div className="flex flex-col">
                  <span
                    className={cn(
                      "text-xs font-semibold font-[family-name:var(--font-jetbrains-mono)]",
                      errorCount > 0 ? "text-rose-400" : "text-white/70"
                    )}
                  >
                    {errorCount}
                  </span>
                  <span className="text-[9px] text-white/30">Errors</span>
                </div>
              </div>
            </div>

            {/* Timing info */}
            <div className="flex items-center gap-4 px-5 py-2 border-b border-white/[0.06] text-[10px] text-white/30 font-[family-name:var(--font-jetbrains-mono)]">
              <span>Started: {formatTime(span.started_at)}</span>
              {span.ended_at && <span>Ended: {formatTime(span.ended_at)}</span>}
            </div>

            {/* Event log */}
            <div className="flex items-center gap-2 px-5 py-2.5 border-b border-white/[0.06]">
              <Wrench className="h-3.5 w-3.5 text-white/30" />
              <span className="text-xs text-white/50 font-medium">
                Recent Events ({lastEvents.length})
              </span>
            </div>
            <div className="flex-1 overflow-y-auto">
              {lastEvents.length === 0 ? (
                <div className="flex items-center justify-center h-32 text-sm text-white/20">
                  No events yet
                </div>
              ) : (
                lastEvents.map((event) => (
                  <EventLine key={event.event_id} event={event} />
                ))
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
