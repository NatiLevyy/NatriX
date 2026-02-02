"use client";

import { useEffect, useRef } from "react";

interface PlayheadProps {
  /** Reference to the scrollable Gantt container */
  containerRef: React.RefObject<HTMLDivElement | null>;
}

/**
 * Overlay playhead line showing "Now" on the timeline.
 * The gantt-task-react library already draws a `todayColor` line,
 * but this component provides a more visible "Now" label + auto-scroll.
 */
export function Playhead({ containerRef }: PlayheadProps) {
  const labelRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to keep the "now" region visible
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    // Find the todayColor element rendered by gantt-task-react
    const scrollToNow = () => {
      const todayLine = container.querySelector("rect[fill]");
      if (todayLine) {
        const rect = todayLine.getBoundingClientRect();
        const containerRect = container.getBoundingClientRect();
        const offsetFromRight = containerRect.right - rect.right;

        // If the today marker is beyond the visible right edge, scroll
        if (offsetFromRight < 50) {
          container.scrollLeft += 100;
        }
      }
    };

    const interval = setInterval(scrollToNow, 5000);
    // Initial scroll after mount
    const timeout = setTimeout(scrollToNow, 500);

    return () => {
      clearInterval(interval);
      clearTimeout(timeout);
    };
  }, [containerRef]);

  return (
    <div
      ref={labelRef}
      className="absolute top-0 right-4 z-10 flex items-center gap-1 px-2 py-1 rounded-b-md bg-cyan-500/10 border border-t-0 border-cyan-500/20"
    >
      <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
      <span className="text-[9px] font-semibold text-cyan-400 uppercase tracking-wide">
        Now
      </span>
    </div>
  );
}
