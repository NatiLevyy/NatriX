"use client";

import { useEffect } from "react";
import { onHostMessage, sendToHost } from "@/lib/post-message";
import { useSettingsStore } from "@/stores/settings-store";
import { useSocketStore } from "@/stores/socket-store";
import { useAgentStore } from "@/stores/agent-store";
import { getSocket } from "@/lib/socket";
import type {
  AgentEvent,
  AgentSpan,
  RegisteredProject,
  SpanStartPayload,
  SpanEndPayload,
} from "@/types/agent";

export function Providers({ children }: { children: React.ReactNode }) {
  const setTheme = useSettingsStore((s) => s.setTheme);
  const setLanguage = useSettingsStore((s) => s.setLanguage);
  const setProjectFilter = useSettingsStore((s) => s.setProjectFilter);
  const setConnected = useSocketStore((s) => s.setConnected);
  const setReconnecting = useSocketStore((s) => s.setReconnecting);
  const setLastEventAt = useSocketStore((s) => s.setLastEventAt);
  const addSpan = useAgentStore((s) => s.addSpan);
  const completeSpan = useAgentStore((s) => s.completeSpan);
  const addEvent = useAgentStore((s) => s.addEvent);
  const registerProject = useAgentStore((s) => s.registerProject);
  const deactivateProject = useAgentStore((s) => s.deactivateProject);

  // postMessage listener
  useEffect(() => {
    const cleanup = onHostMessage((msg) => {
      switch (msg.type) {
        case "theme":
          setTheme(msg.payload.theme);
          if (msg.payload.theme === "dark") {
            document.documentElement.classList.add("dark");
          } else {
            document.documentElement.classList.remove("dark");
          }
          break;
        case "language":
          setLanguage(msg.payload.lang);
          document.documentElement.lang = msg.payload.lang;
          document.documentElement.dir =
            msg.payload.lang === "he" ? "rtl" : "ltr";
          break;
        case "filter":
          setProjectFilter(msg.payload.project);
          break;
      }
    });

    sendToHost({ type: "ready", payload: {} });

    return cleanup;
  }, [setTheme, setLanguage, setProjectFilter]);

  // Socket.IO connection + agent events
  useEffect(() => {
    const socket = getSocket();

    socket.on("connect", () => {
      setConnected(true);
      setReconnecting(false);

      // Fetch current active spans on connect
      fetch("http://localhost:8000/api/spans/active")
        .then((res) => (res.ok ? res.json() : []))
        .then((spans: AgentSpan[]) => {
          spans.forEach((span) => addSpan(span));
        })
        .catch(() => {});

      // Fetch registered projects on connect
      fetch("http://localhost:8000/api/projects/active")
        .then((res) => (res.ok ? res.json() : { projects: [] }))
        .then((data: { projects: RegisteredProject[] }) => {
          data.projects.forEach((p) => registerProject(p));
        })
        .catch(() => {});
    });

    socket.on("disconnect", () => {
      setConnected(false);
    });

    socket.on("reconnect_attempt", () => {
      setReconnecting(true);
    });

    socket.on("reconnect", () => {
      setConnected(true);
      setReconnecting(false);
    });

    socket.on("reconnect_failed", () => {
      setReconnecting(false);
      setConnected(false);
    });

    // Agent events
    socket.on("agent:event", (payload: AgentEvent) => {
      addEvent(payload);
      setLastEventAt(payload.timestamp);
    });

    socket.on("agent:span_start", (payload: SpanStartPayload) => {
      const span: AgentSpan = {
        id: payload.span_id,
        session_id: payload.session_id,
        parent_span_id: payload.parent_span_id,
        agent_type: payload.agent_type,
        project_name: payload.project_name,
        status: "active",
        started_at: payload.started_at,
        ended_at: null,
        total_events: 0,
      };
      addSpan(span);
    });

    socket.on("agent:span_end", (payload: SpanEndPayload) => {
      completeSpan(payload.span_id, payload.status, payload.ended_at);
    });

    // Project events
    socket.on("project:register", (payload: RegisteredProject) => {
      registerProject(payload);
    });

    socket.on("project:inactive", (payload: RegisteredProject) => {
      deactivateProject(payload.name);
    });

    return () => {
      socket.off("connect");
      socket.off("disconnect");
      socket.off("reconnect_attempt");
      socket.off("reconnect");
      socket.off("reconnect_failed");
      socket.off("agent:event");
      socket.off("agent:span_start");
      socket.off("agent:span_end");
      socket.off("project:register");
      socket.off("project:inactive");
      socket.disconnect();
    };
  }, [setConnected, setReconnecting, setLastEventAt, addSpan, completeSpan, addEvent, registerProject, deactivateProject]);

  return <>{children}</>;
}
