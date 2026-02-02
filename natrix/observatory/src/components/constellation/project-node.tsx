"use client";

import { memo } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { FolderOpen } from "lucide-react";
import { cn } from "@/lib/utils";

export interface ProjectNodeData {
  label: string;
  activeCount: number;
  hasErrors: boolean;
  [key: string]: unknown;
}

function ProjectNodeComponent({ data }: NodeProps) {
  const { label, activeCount, hasErrors } = data as unknown as ProjectNodeData;

  return (
    <div
      className={cn(
        "relative px-5 py-3.5 rounded-xl min-w-[180px]",
        "bg-[#0c0c1d]/80 backdrop-blur-xl",
        "border-2 transition-colors duration-300",
        hasErrors
          ? "border-rose-500/60 shadow-[0_0_20px_-4px_rgba(244,63,94,0.3)]"
          : "border-cyan-500/40 shadow-[0_0_20px_-4px_rgba(6,182,212,0.2)]"
      )}
    >
      <div className="flex items-center gap-3">
        <div
          className={cn(
            "w-8 h-8 rounded-lg flex items-center justify-center",
            "bg-gradient-to-br from-cyan-500/20 to-blue-600/20",
            "border border-cyan-500/30"
          )}
        >
          <FolderOpen className="h-4 w-4 text-cyan-400" />
        </div>
        <div className="flex flex-col">
          <span className="text-sm font-bold text-white/90 leading-none">
            {label}
          </span>
          <span className="text-[10px] text-white/40 mt-1 font-[family-name:var(--font-jetbrains-mono)]">
            {activeCount} active agent{activeCount !== 1 ? "s" : ""}
          </span>
        </div>
      </div>

      {/* Source handle (bottom) */}
      <Handle
        type="source"
        position={Position.Bottom}
        className="!w-2 !h-2 !bg-cyan-500/60 !border-cyan-400/40"
      />
    </div>
  );
}

export const ProjectNode = memo(ProjectNodeComponent);
