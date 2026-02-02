"use client";

import { useEffect } from "react";
import { onHostMessage, sendToHost } from "@/lib/post-message";
import { useSettingsStore } from "@/stores/settings-store";
import { useSocketStore } from "@/stores/socket-store";
import { getSocket } from "@/lib/socket";

export function Providers({ children }: { children: React.ReactNode }) {
  const setTheme = useSettingsStore((s) => s.setTheme);
  const setLanguage = useSettingsStore((s) => s.setLanguage);
  const setProjectFilter = useSettingsStore((s) => s.setProjectFilter);
  const setConnected = useSocketStore((s) => s.setConnected);
  const setReconnecting = useSocketStore((s) => s.setReconnecting);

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
          document.documentElement.dir = msg.payload.lang === "he" ? "rtl" : "ltr";
          break;
        case "filter":
          setProjectFilter(msg.payload.project);
          break;
      }
    });

    sendToHost({ type: "ready", payload: {} });

    return cleanup;
  }, [setTheme, setLanguage, setProjectFilter]);

  // Socket.IO connection
  useEffect(() => {
    const socket = getSocket();

    socket.on("connect", () => {
      setConnected(true);
      setReconnecting(false);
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

    return () => {
      socket.off("connect");
      socket.off("disconnect");
      socket.off("reconnect_attempt");
      socket.off("reconnect");
      socket.off("reconnect_failed");
      socket.disconnect();
    };
  }, [setConnected, setReconnecting]);

  return <>{children}</>;
}
