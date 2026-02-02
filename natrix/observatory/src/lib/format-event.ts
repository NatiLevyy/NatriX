import type { AgentEvent } from "@/types/agent";

const ANSI = {
  reset: "\x1b[0m",
  dim: "\x1b[90m",
  cyan: "\x1b[36m",
  green: "\x1b[32m",
  red: "\x1b[31m",
  yellow: "\x1b[33m",
  bold: "\x1b[1m",
  magenta: "\x1b[35m",
  white: "\x1b[97m",
  bgRed: "\x1b[41m",
} as const;

function colorize(text: string, color: keyof typeof ANSI): string {
  return `${ANSI[color]}${text}${ANSI.reset}`;
}

function formatTime(iso: string): string {
  try {
    const d = new Date(iso);
    return d.toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
  } catch {
    return "??:??:??";
  }
}

function summarize(text: string, maxLen: number): string {
  if (!text) return "";
  // Try to parse JSON for prettier summary
  try {
    const parsed = JSON.parse(text);
    if (typeof parsed === "string") {
      return parsed.length > maxLen
        ? parsed.slice(0, maxLen - 3) + "..."
        : parsed;
    }
    if (typeof parsed === "object" && parsed !== null) {
      // Show key fields
      const keys = Object.keys(parsed);
      const preview = keys
        .slice(0, 3)
        .map((k) => {
          const v = parsed[k];
          const val =
            typeof v === "string"
              ? v.length > 40
                ? v.slice(0, 37) + "..."
                : v
              : JSON.stringify(v);
          return `${k}: ${val}`;
        })
        .join(", ");
      return preview.length > maxLen
        ? preview.slice(0, maxLen - 3) + "..."
        : preview;
    }
  } catch {
    // Not JSON, treat as plain text
  }
  const clean = text.replace(/[\r\n]+/g, " ").trim();
  return clean.length > maxLen ? clean.slice(0, maxLen - 3) + "..." : clean;
}

export function formatEventForTerminal(event: AgentEvent): string {
  const time = formatTime(event.timestamp);
  const tool = colorize(event.tool_name, "cyan");

  const statusText =
    event.status === "success"
      ? colorize("SUCCESS", "green")
      : event.status === "error"
        ? colorize("ERROR", "red")
        : colorize("PENDING", "yellow");

  const duration = event.duration_ms ? ` ${colorize(`${event.duration_ms}ms`, "dim")}` : "";

  const separator = colorize(" ─── ", "dim");
  let lines = `${colorize(`[${time}]`, "dim")} ${tool}${separator}${statusText}${duration}\r\n`;

  // Input summary
  const input = summarize(event.tool_input, 120);
  if (input) {
    lines += `  ${colorize("└─", "dim")} ${colorize(input, "yellow")}\r\n`;
  }

  // Output summary for errors or short outputs
  if (event.status === "error" || (event.tool_output && event.tool_output.length < 200)) {
    const output = summarize(event.tool_output, 120);
    if (output) {
      const outputColor = event.status === "error" ? "red" : "white";
      lines += `  ${colorize("└─", "dim")} ${colorize(output, outputColor)}\r\n`;
    }
  }

  return lines;
}

export function formatSpanHeader(agentType: string, projectName: string): string {
  const line = "═".repeat(50);
  return (
    `${colorize(line, "dim")}\r\n` +
    `  ${colorize("▶", "cyan")} ${colorize(agentType.toUpperCase(), "bold")} ${colorize("agent", "dim")} · ${colorize(projectName, "magenta")}\r\n` +
    `${colorize(line, "dim")}\r\n`
  );
}
