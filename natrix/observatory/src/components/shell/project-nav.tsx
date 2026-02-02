"use client";

import { useMemo, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAgentStore } from "@/stores/agent-store";
import { useSettingsStore } from "@/stores/settings-store";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";
import {
  FolderOpen,
  Layers,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

interface ProjectItem {
  name: string;
  activeCount: number;
  hasErrors: boolean;
}

export function ProjectNav() {
  const [collapsed, setCollapsed] = useState(false);
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const projectFilter = useSettingsStore((s) => s.projectFilter);
  const setProjectFilter = useSettingsStore((s) => s.setProjectFilter);

  const { activeProjects, completedProjects } = useMemo(() => {
    const active = new Map<string, ProjectItem>();
    const completedNames = new Set<string>();

    activeSpans.forEach((span) => {
      const existing = active.get(span.project_name);
      if (existing) {
        existing.activeCount++;
        if (span.status === "error") existing.hasErrors = true;
      } else {
        active.set(span.project_name, {
          name: span.project_name,
          activeCount: 1,
          hasErrors: span.status === "error",
        });
      }
    });

    completedSpans.forEach((span) => {
      if (!active.has(span.project_name)) {
        completedNames.add(span.project_name);
      }
    });

    return {
      activeProjects: Array.from(active.values()),
      completedProjects: Array.from(completedNames),
    };
  }, [activeSpans, completedSpans]);

  if (collapsed) {
    return (
      <motion.div
        initial={{ width: 40 }}
        animate={{ width: 40 }}
        className="flex flex-col items-center py-3 px-1.5 border-r border-white/[0.05] glass-sidebar"
      >
        <button
          onClick={() => setCollapsed(false)}
          className="p-1.5 rounded-md hover:bg-white/5 transition-colors text-white/30 hover:text-white/60 btn-interactive"
          title="Show projects"
        >
          <ChevronRight className="h-4 w-4" />
        </button>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ width: 240 }}
      animate={{ width: 240 }}
      className="flex-shrink-0 border-r border-white/[0.05] glass-sidebar flex flex-col"
      style={{ width: 240 }}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-3 py-2.5 border-b border-white/[0.05]">
        <h3 className="text-xs font-medium text-white/50 font-[family-name:var(--font-jetbrains-mono)]">
          Projects
        </h3>
        <button
          onClick={() => setCollapsed(true)}
          className="p-1 rounded hover:bg-white/5 transition-colors text-white/20 hover:text-white/50 btn-interactive"
          title="Collapse"
        >
          <ChevronLeft className="h-3.5 w-3.5" />
        </button>
      </div>

      <ScrollArea className="flex-1">
        <div className="p-2 space-y-1">
          {/* All Projects */}
          <button
            onClick={() => setProjectFilter(null)}
            className={cn(
              "w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-left transition-all",
              "btn-interactive",
              projectFilter === null
                ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20"
                : "hover:bg-white/[0.03] text-white/50 border border-transparent"
            )}
          >
            <Layers className="h-3.5 w-3.5 flex-shrink-0" />
            <span className="text-xs font-medium flex-1">All Projects</span>
            <span className="text-[10px] text-white/20">
              {activeSpans.size}
            </span>
          </button>

          {/* Active projects */}
          {activeProjects.length > 0 && (
            <div className="pt-2">
              <p className="text-[9px] uppercase tracking-wider text-white/20 px-2.5 mb-1.5">
                Active
              </p>
              <AnimatePresence mode="popLayout">
                {activeProjects.map((project) => (
                  <motion.div
                    key={project.name}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -10 }}
                  >
                    <button
                      onClick={() => setProjectFilter(project.name)}
                      className={cn(
                        "w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-left transition-all",
                        "btn-interactive",
                        projectFilter === project.name
                          ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20"
                          : "hover:bg-white/[0.03] text-white/50 border border-transparent"
                      )}
                    >
                      <div className="relative flex-shrink-0">
                        <FolderOpen className="h-3.5 w-3.5" />
                        <div
                          className={cn(
                            "absolute -top-0.5 -right-1 w-1.5 h-1.5 rounded-full",
                            project.hasErrors ? "bg-rose-500" : "bg-cyan-400",
                            !project.hasErrors && "status-dot-active"
                          )}
                        />
                      </div>
                      <span className="text-xs truncate flex-1">
                        {project.name}
                      </span>
                      <span
                        className={cn(
                          "text-[10px] px-1.5 py-0.5 rounded-full",
                          "bg-white/5 text-white/30"
                        )}
                      >
                        {project.activeCount}
                      </span>
                    </button>
                  </motion.div>
                ))}
              </AnimatePresence>
            </div>
          )}

          {/* Completed projects (dimmed) */}
          {completedProjects.length > 0 && (
            <div className="pt-2">
              <p className="text-[9px] uppercase tracking-wider text-white/15 px-2.5 mb-1.5">
                Recent
              </p>
              {completedProjects.map((name) => (
                <button
                  key={name}
                  onClick={() => setProjectFilter(name)}
                  className={cn(
                    "w-full flex items-center gap-2.5 px-2.5 py-1.5 rounded-lg text-left transition-all",
                    "btn-interactive",
                    projectFilter === name
                      ? "bg-white/5 text-white/40 border border-white/10"
                      : "hover:bg-white/[0.02] text-white/25 border border-transparent"
                  )}
                >
                  <FolderOpen className="h-3 w-3 flex-shrink-0 opacity-50" />
                  <span className="text-[11px] truncate">{name}</span>
                </button>
              ))}
            </div>
          )}

          {/* Empty state */}
          {activeProjects.length === 0 && completedProjects.length === 0 && (
            <div className="py-8 px-4 flex flex-col items-center gap-2">
              <div className="w-8 h-8 rounded-lg skeleton" />
              <p className="text-[11px] text-white/15 text-center">
                No projects detected yet
              </p>
            </div>
          )}
        </div>
      </ScrollArea>
    </motion.div>
  );
}
