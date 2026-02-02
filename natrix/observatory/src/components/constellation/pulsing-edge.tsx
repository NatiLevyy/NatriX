"use client";

import { memo } from "react";
import {
  BaseEdge,
  getSmoothStepPath,
  type EdgeProps,
} from "@xyflow/react";

export interface PulsingEdgeData {
  isActive?: boolean;
  [key: string]: unknown;
}

function PulsingEdgeComponent({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  data,
  markerEnd,
}: EdgeProps) {
  const isActive = (data as PulsingEdgeData | undefined)?.isActive ?? false;

  const [edgePath] = getSmoothStepPath({
    sourceX,
    sourceY,
    targetX,
    targetY,
    sourcePosition,
    targetPosition,
    borderRadius: 16,
  });

  return (
    <>
      {/* Background edge (subtle) */}
      <BaseEdge
        id={`${id}-bg`}
        path={edgePath}
        style={{
          stroke: isActive ? "rgba(6, 182, 212, 0.15)" : "rgba(255, 255, 255, 0.05)",
          strokeWidth: 3,
        }}
      />
      {/* Foreground edge */}
      <BaseEdge
        id={id}
        path={edgePath}
        markerEnd={markerEnd}
        style={{
          stroke: isActive ? "rgba(6, 182, 212, 0.6)" : "rgba(255, 255, 255, 0.12)",
          strokeWidth: 1.5,
          strokeDasharray: isActive ? "6 4" : "none",
          animation: isActive ? "constellation-dash 1.5s linear infinite" : "none",
        }}
      />
      {/* Glow effect for active */}
      {isActive && (
        <BaseEdge
          id={`${id}-glow`}
          path={edgePath}
          style={{
            stroke: "rgba(6, 182, 212, 0.25)",
            strokeWidth: 6,
            filter: "blur(4px)",
          }}
        />
      )}
    </>
  );
}

export const PulsingEdge = memo(PulsingEdgeComponent);
