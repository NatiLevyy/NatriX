export interface AgentSpan {
  id: string;
  session_id: string;
  parent_span_id: string | null;
  agent_type: string;
  project_name: string;
  status: "active" | "completed" | "error";
  started_at: string;
  ended_at: string | null;
  total_events: number;
}

export interface AgentEvent {
  event_id: string;
  session_id: string;
  span_id: string | null;
  project_name: string;
  tool_name: string;
  tool_input: string;
  tool_output: string;
  status: "success" | "error" | "pending";
  event_type: string;
  timestamp: string;
  duration_ms: number | null;
}

export interface SpanStartPayload {
  span_id: string;
  session_id: string;
  parent_span_id: string | null;
  agent_type: string;
  project_name: string;
  started_at: string;
}

export interface SpanEndPayload {
  span_id: string;
  status: "completed" | "error";
  ended_at: string;
  summary: string | null;
}

export interface RegisteredProject {
  name: string;
  dir: string;
  status: "active" | "inactive";
  last_heartbeat: string;
  registered_at: string;
}
