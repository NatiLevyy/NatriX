import { create } from "zustand";
import type { AgentSpan, AgentEvent, RegisteredProject } from "@/types/agent";

const MAX_COMPLETED_SPANS = 20;
const MAX_EVENTS_PER_SPAN = 200;

interface AgentState {
  activeSpans: Map<string, AgentSpan>;
  completedSpans: AgentSpan[];
  spanEvents: Map<string, AgentEvent[]>;
  activeProjects: Set<string>;
  registeredProjects: Map<string, RegisteredProject>;
  totalEventsToday: number;
  totalErrors: number;

  addSpan: (span: AgentSpan) => void;
  updateSpan: (spanId: string, updates: Partial<AgentSpan>) => void;
  completeSpan: (spanId: string, status: "completed" | "error", endedAt: string) => void;
  addEvent: (event: AgentEvent) => void;
  clearCompleted: () => void;
  registerProject: (project: RegisteredProject) => void;
  deactivateProject: (name: string) => void;
}

function rebuildActiveProjects(
  activeSpans: Map<string, AgentSpan>,
  registeredProjects: Map<string, RegisteredProject>
): Set<string> {
  const projects = new Set<string>();
  activeSpans.forEach((span) => projects.add(span.project_name));
  registeredProjects.forEach((p) => {
    if (p.status === "active") projects.add(p.name);
  });
  return projects;
}

export const useAgentStore = create<AgentState>((set) => ({
  activeSpans: new Map(),
  completedSpans: [],
  spanEvents: new Map(),
  activeProjects: new Set(),
  registeredProjects: new Map(),
  totalEventsToday: 0,
  totalErrors: 0,

  addSpan: (span) =>
    set((state) => {
      const newSpans = new Map(state.activeSpans);
      newSpans.set(span.id, span);
      return {
        activeSpans: newSpans,
        activeProjects: rebuildActiveProjects(newSpans, state.registeredProjects),
      };
    }),

  updateSpan: (spanId, updates) =>
    set((state) => {
      const existing = state.activeSpans.get(spanId);
      if (!existing) return state;
      const newSpans = new Map(state.activeSpans);
      newSpans.set(spanId, { ...existing, ...updates });
      return {
        activeSpans: newSpans,
        activeProjects: rebuildActiveProjects(newSpans, state.registeredProjects),
      };
    }),

  completeSpan: (spanId, status, endedAt) =>
    set((state) => {
      const span = state.activeSpans.get(spanId);
      if (!span) return state;

      const newActive = new Map(state.activeSpans);
      newActive.delete(spanId);

      const completed: AgentSpan = { ...span, status, ended_at: endedAt };
      const newCompleted = [completed, ...state.completedSpans].slice(
        0,
        MAX_COMPLETED_SPANS
      );

      return {
        activeSpans: newActive,
        completedSpans: newCompleted,
        activeProjects: rebuildActiveProjects(newActive, state.registeredProjects),
        totalErrors:
          status === "error" ? state.totalErrors + 1 : state.totalErrors,
      };
    }),

  addEvent: (event) =>
    set((state) => {
      const spanId = event.span_id ?? "__unassigned__";
      const existing = state.spanEvents.get(spanId) ?? [];
      const updated = [...existing, event].slice(-MAX_EVENTS_PER_SPAN);

      const newSpanEvents = new Map(state.spanEvents);
      newSpanEvents.set(spanId, updated);

      // Update span total_events count
      const newActive = new Map(state.activeSpans);
      const span = newActive.get(spanId);
      if (span) {
        newActive.set(spanId, {
          ...span,
          total_events: span.total_events + 1,
        });
      }

      return {
        spanEvents: newSpanEvents,
        activeSpans: span ? newActive : state.activeSpans,
        totalEventsToday: state.totalEventsToday + 1,
        totalErrors:
          event.status === "error"
            ? state.totalErrors + 1
            : state.totalErrors,
      };
    }),

  clearCompleted: () =>
    set(() => ({
      completedSpans: [],
    })),

  registerProject: (project) =>
    set((state) => {
      const newRegistered = new Map(state.registeredProjects);
      newRegistered.set(project.name, project);
      return {
        registeredProjects: newRegistered,
        activeProjects: rebuildActiveProjects(state.activeSpans, newRegistered),
      };
    }),

  deactivateProject: (name) =>
    set((state) => {
      const existing = state.registeredProjects.get(name);
      if (!existing) return state;
      const newRegistered = new Map(state.registeredProjects);
      newRegistered.set(name, { ...existing, status: "inactive" });
      return {
        registeredProjects: newRegistered,
        activeProjects: rebuildActiveProjects(state.activeSpans, newRegistered),
      };
    }),
}));
