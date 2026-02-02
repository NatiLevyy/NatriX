"use client";

import { useSocketStore } from "@/stores/socket-store";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";

export function ConnectionStatus() {
  const connected = useSocketStore((s) => s.connected);
  const reconnecting = useSocketStore((s) => s.reconnecting);

  const status = reconnecting
    ? "reconnecting"
    : connected
      ? "connected"
      : "disconnected";

  const label =
    status === "connected"
      ? "Connected to backend"
      : status === "reconnecting"
        ? "Reconnecting..."
        : "Disconnected from backend";

  return (
    <TooltipProvider>
      <Tooltip>
        <TooltipTrigger asChild>
          <div className="flex items-center gap-2">
            <div
              className={`h-2.5 w-2.5 rounded-full ${
                status === "connected"
                  ? "bg-[var(--success)]"
                  : status === "reconnecting"
                    ? "bg-[var(--warning)] animate-spin"
                    : "bg-[var(--error)]"
              }`}
              style={{
                animation:
                  status === "connected"
                    ? "pulse-green 2s ease-in-out infinite"
                    : status === "reconnecting"
                      ? "pulse-amber 1s ease-in-out infinite"
                      : undefined,
              }}
            />
            <span className="text-xs text-muted-foreground font-[family-name:var(--font-jetbrains-mono)]">
              {status === "connected"
                ? "Live"
                : status === "reconnecting"
                  ? "Reconnecting"
                  : "Offline"}
            </span>
          </div>
        </TooltipTrigger>
        <TooltipContent>
          <p>{label}</p>
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
