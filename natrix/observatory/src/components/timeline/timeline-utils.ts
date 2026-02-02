import type { AgentSpan } from "@/types/agent";
import type { Task } from "gantt-task-react";

/** Map span status to a color for Gantt bars */
export function statusToColor(status: string): string {
  switch (status) {
    case "active":
      return "#06b6d4"; // cyan-500
    case "completed":
      return "#10b981"; // emerald-500
    case "error":
      return "#f43f5e"; // rose-500
    default:
      return "#64748b"; // slate-500
  }
}

/** Map span status to a progress-bar color */
function statusToProgressColor(status: string): string {
  switch (status) {
    case "active":
      return "#22d3ee"; // cyan-400
    case "completed":
      return "#34d399"; // emerald-400
    case "error":
      return "#fb7185"; // rose-400
    default:
      return "#94a3b8"; // slate-400
  }
}

/** Convert an AgentSpan into a gantt-task-react Task */
export function spanToTask(span: AgentSpan): Task {
  const start = new Date(span.started_at);
  // Active spans extend to "now"; completed/error use their actual end time
  const end = span.ended_at ? new Date(span.ended_at) : new Date();

  // Ensure end is at least 1 second after start (gantt requires positive duration)
  if (end.getTime() <= start.getTime()) {
    end.setTime(start.getTime() + 1000);
  }

  return {
    id: span.id,
    name: `${span.project_name} / ${span.agent_type}`,
    start,
    end,
    progress: span.status === "completed" ? 100 : span.status === "error" ? 100 : 50,
    type: "task",
    project: span.project_name,
    dependencies: span.parent_span_id ? [span.parent_span_id] : [],
    styles: {
      backgroundColor: statusToColor(span.status),
      progressColor: statusToProgressColor(span.status),
      backgroundSelectedColor: statusToColor(span.status),
      progressSelectedColor: statusToProgressColor(span.status),
    },
  };
}

/** Create project-level parent tasks for grouping */
export function createProjectTasks(spans: AgentSpan[]): Task[] {
  const projectMap = new Map<string, { start: Date; end: Date }>();

  for (const span of spans) {
    const start = new Date(span.started_at);
    const end = span.ended_at ? new Date(span.ended_at) : new Date();
    const existing = projectMap.get(span.project_name);
    if (existing) {
      if (start < existing.start) existing.start = start;
      if (end > existing.end) existing.end = end;
    } else {
      projectMap.set(span.project_name, { start, end });
    }
  }

  const tasks: Task[] = [];
  projectMap.forEach((range, name) => {
    // Ensure positive duration
    const end = range.end.getTime() <= range.start.getTime()
      ? new Date(range.start.getTime() + 1000)
      : range.end;
    tasks.push({
      id: `project-${name}`,
      name,
      start: range.start,
      end,
      progress: 0,
      type: "project",
      hideChildren: false,
    });
  });

  return tasks;
}

/** Build the full task list: project parents + child spans */
export function buildTaskList(spans: AgentSpan[]): Task[] {
  if (spans.length === 0) return [];

  const projectTasks = createProjectTasks(spans);
  const spanTasks = spans.map((span) => {
    const task = spanToTask(span);
    // Attach to project parent
    task.project = `project-${span.project_name}`;
    return task;
  });

  // Sort: projects first, then spans by start time
  return [
    ...projectTasks,
    ...spanTasks.sort(
      (a, b) => a.start.getTime() - b.start.getTime()
    ),
  ];
}
