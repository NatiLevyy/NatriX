"use client";

import { useEffect, useRef, useCallback } from "react";
import { useAgentStore } from "@/stores/agent-store";
import { formatEventForTerminal, formatSpanHeader } from "@/lib/format-event";
import type { AgentSpan } from "@/types/agent";
import { cn } from "@/lib/utils";
import "@xterm/xterm/css/xterm.css";

interface AgentTerminalProps {
  span: AgentSpan;
  isMinimized: boolean;
}

export function AgentTerminal({ span, isMinimized }: AgentTerminalProps) {
  const terminalRef = useRef<HTMLDivElement>(null);
  const xtermRef = useRef<import("@xterm/xterm").Terminal | null>(null);
  const fitAddonRef = useRef<import("@xterm/addon-fit").FitAddon | null>(null);
  const writtenCountRef = useRef(0);

  const events = useAgentStore(
    useCallback(
      (state) => state.spanEvents.get(span.id) ?? [],
      [span.id]
    )
  );

  // Initialize xterm
  useEffect(() => {
    if (!terminalRef.current || isMinimized) return;

    let terminal: import("@xterm/xterm").Terminal;
    let fitAddon: import("@xterm/addon-fit").FitAddon;
    let mounted = true;

    async function init() {
      const { Terminal } = await import("@xterm/xterm");
      const { FitAddon } = await import("@xterm/addon-fit");

      if (!mounted || !terminalRef.current) return;

      terminal = new Terminal({
        theme: {
          background: "#0c0c1d",
          foreground: "#e4e4e7",
          cursor: "#06b6d4",
          cursorAccent: "#0c0c1d",
          selectionBackground: "#3b82f640",
          black: "#09090b",
          red: "#f43f5e",
          green: "#10b981",
          yellow: "#f59e0b",
          blue: "#3b82f6",
          magenta: "#a855f7",
          cyan: "#06b6d4",
          white: "#e4e4e7",
          brightBlack: "#71717a",
          brightRed: "#fb7185",
          brightGreen: "#34d399",
          brightYellow: "#fbbf24",
          brightBlue: "#60a5fa",
          brightMagenta: "#c084fc",
          brightCyan: "#22d3ee",
          brightWhite: "#fafafa",
        },
        fontFamily: "'JetBrains Mono', 'Cascadia Code', 'Consolas', monospace",
        fontSize: 13,
        lineHeight: 1.4,
        scrollback: 1000,
        disableStdin: true,
        cursorBlink: false,
        cursorStyle: "bar",
        cursorInactiveStyle: "none",
        convertEol: true,
        allowProposedApi: true,
      });

      fitAddon = new FitAddon();
      terminal.loadAddon(fitAddon);
      terminal.open(terminalRef.current!);

      // Small delay for DOM to settle
      requestAnimationFrame(() => {
        if (!mounted) return;
        try {
          fitAddon.fit();
        } catch {
          // Container may not be visible yet
        }
      });

      xtermRef.current = terminal;
      fitAddonRef.current = fitAddon;

      // Write span header
      terminal.write(formatSpanHeader(span.agent_type, span.project_name));

      // Write existing events (catch-up)
      const existingEvents =
        useAgentStore.getState().spanEvents.get(span.id) ?? [];
      existingEvents.forEach((evt) => {
        terminal.write(formatEventForTerminal(evt));
      });
      writtenCountRef.current = existingEvents.length;
    }

    init();

    return () => {
      mounted = false;
      if (terminal) terminal.dispose();
      xtermRef.current = null;
      fitAddonRef.current = null;
      writtenCountRef.current = 0;
    };
  }, [span.id, span.agent_type, span.project_name, isMinimized]);

  // Write new events as they arrive
  useEffect(() => {
    const term = xtermRef.current;
    if (!term || isMinimized) return;

    const newEvents = events.slice(writtenCountRef.current);
    newEvents.forEach((evt) => {
      term.write(formatEventForTerminal(evt));
    });
    writtenCountRef.current = events.length;

    // Auto-scroll to bottom
    if (newEvents.length > 0) {
      term.scrollToBottom();
    }
  }, [events, isMinimized]);

  // Handle resize
  useEffect(() => {
    if (isMinimized) return;
    const handleResize = () => {
      try {
        fitAddonRef.current?.fit();
      } catch {
        // Ignore fit errors during transitions
      }
    };

    const observer = new ResizeObserver(handleResize);
    if (terminalRef.current) {
      observer.observe(terminalRef.current);
    }
    window.addEventListener("resize", handleResize);

    return () => {
      observer.disconnect();
      window.removeEventListener("resize", handleResize);
    };
  }, [isMinimized]);

  if (isMinimized) return null;

  return (
    <div
      ref={terminalRef}
      className={cn(
        "flex-1 min-h-[200px] rounded-b-lg overflow-hidden",
        "bg-[#0c0c1d]"
      )}
    />
  );
}
