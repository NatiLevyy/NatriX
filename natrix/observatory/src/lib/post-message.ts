// Types for messages between NatriX host and Observatory

export type HostMessage =
  | { type: "theme"; payload: { theme: "dark" | "light" } }
  | { type: "language"; payload: { lang: "en" | "he" } }
  | { type: "filter"; payload: { project: string | null } };

export type ObservatoryMessage =
  | { type: "ready"; payload: Record<string, never> }
  | { type: "status"; payload: { activeAgents: number; totalEvents: number } };

const ALLOWED_ORIGIN = "http://localhost:3000";

export function sendToHost(msg: ObservatoryMessage) {
  window.parent.postMessage(msg, ALLOWED_ORIGIN);
}

export function onHostMessage(handler: (msg: HostMessage) => void) {
  const listener = (event: MessageEvent) => {
    if (event.origin !== ALLOWED_ORIGIN) return;
    handler(event.data as HostMessage);
  };
  window.addEventListener("message", listener);
  return () => window.removeEventListener("message", listener);
}
