import type { AgentSpan, AgentEvent } from "@/types/agent";

export type Stage = "queued" | "working" | "awaiting" | "completed" | "failed";

export interface StageConfig {
  id: Stage;
  label: string;
  color: string;        // Tailwind text/bg class prefix
  dotColor: string;     // Tailwind bg class for the dot
  borderColor: string;  // Tailwind border class for cards
  bgColor: string;      // Tailwind bg class for column header
}

export const STAGES: StageConfig[] = [
  {
    id: "queued",
    label: "Queued",
    color: "slate",
    dotColor: "bg-slate-400",
    borderColor: "border-slate-500/30",
    bgColor: "bg-slate-500/10",
  },
  {
    id: "working",
    label: "Working",
    color: "cyan",
    dotColor: "bg-cyan-400",
    borderColor: "border-cyan-500/30",
    bgColor: "bg-cyan-500/10",
  },
  {
    id: "awaiting",
    label: "Awaiting",
    color: "amber",
    dotColor: "bg-amber-400",
    borderColor: "border-amber-500/30",
    bgColor: "bg-amber-500/10",
  },
  {
    id: "completed",
    label: "Completed",
    color: "emerald",
    dotColor: "bg-emerald-400",
    borderColor: "border-emerald-500/30",
    bgColor: "bg-emerald-500/10",
  },
  {
    id: "failed",
    label: "Failed",
    color: "rose",
    dotColor: "bg-rose-400",
    borderColor: "border-rose-500/30",
    bgColor: "bg-rose-500/10",
  },
];

export function detectStage(
  span: AgentSpan,
  lastEventTime: Date | null
): Stage {
  if (span.status === "completed") return "completed";
  if (span.status === "error") return "failed";
  if (span.total_events === 0) return "queued";

  if (lastEventTime) {
    const secondsSinceLastEvent =
      (Date.now() - lastEventTime.getTime()) / 1000;
    if (secondsSinceLastEvent > 10) return "awaiting";
  }

  return "working";
}

export function getLastEventTime(events: AgentEvent[]): Date | null {
  if (events.length === 0) return null;
  const last = events[events.length - 1];
  return new Date(last.timestamp);
}

export function getLastToolName(events: AgentEvent[]): string | null {
  if (events.length === 0) return null;
  return events[events.length - 1].tool_name;
}

export function getElapsedTime(startedAt: string, endedAt: string | null): string {
  const start = new Date(startedAt).getTime();
  const end = endedAt ? new Date(endedAt).getTime() : Date.now();
  const seconds = Math.floor((end - start) / 1000);

  if (seconds < 60) return `${seconds}s`;
  const minutes = Math.floor(seconds / 60);
  const remainSec = seconds % 60;
  if (minutes < 60) return `${minutes}m ${remainSec}s`;
  const hours = Math.floor(minutes / 60);
  const remainMin = minutes % 60;
  return `${hours}h ${remainMin}m`;
}
