"use client";

import { ConnectionStatus } from "@/components/shell/connection-status";

export default function Home() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-background">
      <div className="flex flex-col items-center gap-6 text-center">
        <div className="flex flex-col items-center gap-3">
          <h1 className="text-2xl font-semibold text-foreground font-[family-name:var(--font-inter)]">
            Observatory
          </h1>
          <p className="text-sm text-muted-foreground font-[family-name:var(--font-jetbrains-mono)]">
            NatriX Mission Control v0.1.0
          </p>
        </div>
        <ConnectionStatus />
      </div>
    </div>
  );
}
