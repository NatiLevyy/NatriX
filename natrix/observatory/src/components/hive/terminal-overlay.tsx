"use client";

import { motion } from "framer-motion";
import { CheckCircle2, XCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import type { AgentSpan } from "@/types/agent";

interface TerminalOverlayProps {
  span: AgentSpan;
}

function getDuration(startedAt: string, endedAt: string | null): string {
  if (!endedAt) return "";
  const start = new Date(startedAt).getTime();
  const end = new Date(endedAt).getTime();
  const ms = Math.max(0, end - start);
  if (ms < 1000) return `${ms}ms`;
  const seconds = Math.floor(ms / 1000);
  if (seconds < 60) return `${seconds}s`;
  const mins = Math.floor(seconds / 60);
  return `${mins}m ${seconds % 60}s`;
}

export function TerminalOverlay({ span }: TerminalOverlayProps) {
  const isError = span.status === "error";
  const duration = getDuration(span.started_at, span.ended_at);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.3 }}
      className={cn(
        "absolute inset-0 flex flex-col items-center justify-center gap-3 rounded-lg z-10",
        "backdrop-blur-md",
        isError
          ? "bg-rose-950/60 border border-rose-500/20"
          : "bg-emerald-950/60 border border-emerald-500/20"
      )}
    >
      <motion.div
        initial={{ scale: 0.5, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ delay: 0.1, type: "spring", stiffness: 200 }}
      >
        {isError ? (
          <XCircle className="h-10 w-10 text-rose-400" />
        ) : (
          <CheckCircle2 className="h-10 w-10 text-emerald-400" />
        )}
      </motion.div>

      <motion.div
        initial={{ y: 10, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.2 }}
        className="text-center"
      >
        <p
          className={cn(
            "text-sm font-semibold font-[family-name:var(--font-jetbrains-mono)]",
            isError ? "text-rose-300" : "text-emerald-300"
          )}
        >
          {isError ? "Error" : "Completed"}
        </p>
        {duration && (
          <p className="text-xs text-white/50 mt-1">{duration}</p>
        )}
        <p className="text-[10px] text-white/30 mt-1">
          {span.total_events} events processed
        </p>
      </motion.div>
    </motion.div>
  );
}
