import { create } from "zustand";

interface SocketState {
  connected: boolean;
  reconnecting: boolean;
  lastEventAt: string | null;
  setConnected: (val: boolean) => void;
  setReconnecting: (val: boolean) => void;
  setLastEventAt: (val: string | null) => void;
}

export const useSocketStore = create<SocketState>((set) => ({
  connected: false,
  reconnecting: false,
  lastEventAt: null,
  setConnected: (connected) => set({ connected }),
  setReconnecting: (reconnecting) => set({ reconnecting }),
  setLastEventAt: (lastEventAt) => set({ lastEventAt }),
}));
