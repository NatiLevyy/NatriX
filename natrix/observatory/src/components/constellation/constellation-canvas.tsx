"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  BackgroundVariant,
  MarkerType,
  type Node,
  type Edge,
} from "@xyflow/react";
import dagre from "dagre";
import "@xyflow/react/dist/style.css";

import { useAgentStore } from "@/stores/agent-store";
import { useSettingsStore } from "@/stores/settings-store";
import { ProjectNode, type ProjectNodeData } from "./project-node";
import { AgentNode, type AgentNodeData } from "./agent-node";
import { PulsingEdge } from "./pulsing-edge";
import { AgentDetailPanel } from "./agent-detail-panel";
import type { AgentSpan, AgentEvent } from "@/types/agent";

// ── dagre layout ──────────────────────────────────────────────

const DAGRE_GRAPH = new dagre.graphlib.Graph();
DAGRE_GRAPH.setDefaultEdgeLabel(() => ({}));

const NODE_WIDTH_PROJECT = 200;
const NODE_HEIGHT_PROJECT = 60;
const NODE_WIDTH_AGENT = 190;
const NODE_HEIGHT_AGENT = 90;

function layoutGraph(nodes: Node[], edges: Edge[]): Node[] {
  DAGRE_GRAPH.setGraph({
    rankdir: "TB",
    ranksep: 70,
    nodesep: 40,
    marginx: 40,
    marginy: 40,
  });

  nodes.forEach((node) => {
    const isProject = node.type === "projectNode";
    DAGRE_GRAPH.setNode(node.id, {
      width: isProject ? NODE_WIDTH_PROJECT : NODE_WIDTH_AGENT,
      height: isProject ? NODE_HEIGHT_PROJECT : NODE_HEIGHT_AGENT,
    });
  });

  edges.forEach((edge) => {
    DAGRE_GRAPH.setEdge(edge.source, edge.target);
  });

  dagre.layout(DAGRE_GRAPH);

  return nodes.map((node) => {
    const pos = DAGRE_GRAPH.node(node.id);
    const isProject = node.type === "projectNode";
    const w = isProject ? NODE_WIDTH_PROJECT : NODE_WIDTH_AGENT;
    const h = isProject ? NODE_HEIGHT_PROJECT : NODE_HEIGHT_AGENT;

    return {
      ...node,
      position: {
        x: pos.x - w / 2,
        y: pos.y - h / 2,
      },
    };
  });
}

// ── Node & edge types ──────────────────────────────────────────

const nodeTypes = {
  projectNode: ProjectNode,
  agentNode: AgentNode,
};

const edgeTypes = {
  pulsingEdge: PulsingEdge,
};

// ── Helper: get last tool name from events ─────────────────────

function getLastTool(
  spanEvents: Map<string, AgentEvent[]>,
  spanId: string
): string | null {
  const events = spanEvents.get(spanId);
  if (!events || events.length === 0) return null;
  return events[events.length - 1].tool_name;
}

// ── Build graph from store data ────────────────────────────────

function buildGraph(
  activeSpans: Map<string, AgentSpan>,
  completedSpans: AgentSpan[],
  spanEvents: Map<string, AgentEvent[]>,
  projectFilter: string | null,
  onSelectAgent: (spanId: string) => void
): { nodes: Node[]; edges: Edge[] } {
  const nodes: Node[] = [];
  const edges: Edge[] = [];
  const projectNodes = new Map<string, string>(); // projectName → nodeId

  // Combine active + completed for full picture
  const allSpans: AgentSpan[] = [];
  activeSpans.forEach((s) => allSpans.push(s));
  completedSpans.forEach((s) => allSpans.push(s));

  // Filter by project
  const filtered = projectFilter
    ? allSpans.filter((s) => s.project_name === projectFilter)
    : allSpans;

  if (filtered.length === 0) return { nodes, edges };

  // Collect unique projects
  const projects = new Set<string>();
  filtered.forEach((s) => projects.add(s.project_name));

  // Create project nodes
  projects.forEach((projectName) => {
    const nodeId = `project-${projectName}`;
    projectNodes.set(projectName, nodeId);

    const projectSpans = filtered.filter((s) => s.project_name === projectName);
    const activeCount = projectSpans.filter((s) => s.status === "active").length;
    const hasErrors = projectSpans.some((s) => s.status === "error");

    nodes.push({
      id: nodeId,
      type: "projectNode",
      position: { x: 0, y: 0 },
      data: {
        label: projectName,
        activeCount,
        hasErrors,
      } satisfies ProjectNodeData,
    });
  });

  // Create agent nodes + edges
  filtered.forEach((span) => {
    const nodeId = `span-${span.id}`;
    const lastTool = getLastTool(spanEvents, span.id);

    nodes.push({
      id: nodeId,
      type: "agentNode",
      position: { x: 0, y: 0 },
      data: {
        spanId: span.id,
        agentType: span.agent_type,
        status: span.status,
        currentTool: lastTool,
        eventCount: span.total_events,
        startedAt: span.started_at,
        projectName: span.project_name,
        onSelectAgent,
      } satisfies AgentNodeData,
    });

    // Edge: parent → child
    if (span.parent_span_id) {
      // Check parent exists in our filtered set
      const parentInFiltered = filtered.some((s) => s.id === span.parent_span_id);
      if (parentInFiltered) {
        edges.push({
          id: `edge-${span.parent_span_id}-${span.id}`,
          source: `span-${span.parent_span_id}`,
          target: nodeId,
          type: "pulsingEdge",
          data: { isActive: span.status === "active" },
          markerEnd: {
            type: MarkerType.ArrowClosed,
            width: 12,
            height: 12,
            color: span.status === "active" ? "rgba(6,182,212,0.5)" : "rgba(255,255,255,0.1)",
          },
        });
      } else {
        // Parent not in filtered set, connect to project
        const projNodeId = projectNodes.get(span.project_name);
        if (projNodeId) {
          edges.push({
            id: `edge-proj-${span.project_name}-${span.id}`,
            source: projNodeId,
            target: nodeId,
            type: "pulsingEdge",
            data: { isActive: span.status === "active" },
            markerEnd: {
              type: MarkerType.ArrowClosed,
              width: 12,
              height: 12,
              color: span.status === "active" ? "rgba(6,182,212,0.5)" : "rgba(255,255,255,0.1)",
            },
          });
        }
      }
    } else {
      // Root span → connect to project node
      const projNodeId = projectNodes.get(span.project_name);
      if (projNodeId) {
        edges.push({
          id: `edge-proj-${span.project_name}-${span.id}`,
          source: projNodeId,
          target: nodeId,
          type: "pulsingEdge",
          data: { isActive: span.status === "active" },
          markerEnd: {
            type: MarkerType.ArrowClosed,
            width: 12,
            height: 12,
            color: span.status === "active" ? "rgba(6,182,212,0.5)" : "rgba(255,255,255,0.1)",
          },
        });
      }
    }
  });

  return { nodes, edges };
}

// ── Main Component ─────────────────────────────────────────────

export function ConstellationCanvas() {
  const activeSpans = useAgentStore((s) => s.activeSpans);
  const completedSpans = useAgentStore((s) => s.completedSpans);
  const spanEvents = useAgentStore((s) => s.spanEvents);
  const projectFilter = useSettingsStore((s) => s.projectFilter);

  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [selectedSpan, setSelectedSpan] = useState<string | null>(null);

  // Debounce layout rebuilds
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const prevSpanKeysRef = useRef<string>("");

  const onSelectAgent = useCallback((spanId: string) => {
    setSelectedSpan(spanId);
  }, []);

  // Track structural changes (span ids/parents) for full relayout
  const spanStructureKey = useMemo(() => {
    const keys: string[] = [];
    activeSpans.forEach((s) => keys.push(`${s.id}:${s.parent_span_id ?? "root"}:${s.status}`));
    completedSpans.forEach((s) => keys.push(`${s.id}:${s.parent_span_id ?? "root"}:${s.status}`));
    return keys.sort().join("|");
  }, [activeSpans, completedSpans]);

  // Full relayout on structural changes (debounced 500ms)
  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);

    debounceRef.current = setTimeout(() => {
      const { nodes: rawNodes, edges: rawEdges } = buildGraph(
        activeSpans,
        completedSpans,
        spanEvents,
        projectFilter,
        onSelectAgent
      );

      if (rawNodes.length === 0) {
        setNodes([]);
        setEdges([]);
        return;
      }

      const laidOut = layoutGraph(rawNodes, rawEdges);
      setNodes(laidOut);
      setEdges(rawEdges);

      prevSpanKeysRef.current = spanStructureKey;
    }, 500);

    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [spanStructureKey, projectFilter, activeSpans, completedSpans, spanEvents, onSelectAgent, setNodes, setEdges]);

  // Lightweight data-only updates (tool, event count) without relayout
  useEffect(() => {
    setNodes((prevNodes) =>
      prevNodes.map((node) => {
        if (node.type !== "agentNode") return node;
        const agentData = node.data as unknown as AgentNodeData;
        const span = activeSpans.get(agentData.spanId);
        if (!span) return node;

        const lastTool = getLastTool(spanEvents, span.id);
        if (
          agentData.currentTool === lastTool &&
          agentData.eventCount === span.total_events &&
          agentData.status === span.status
        ) {
          return node; // no change
        }

        return {
          ...node,
          data: {
            ...node.data,
            currentTool: lastTool,
            eventCount: span.total_events,
            status: span.status,
          },
        };
      })
    );
  }, [spanEvents, activeSpans, setNodes]);

  const isEmpty = nodes.length === 0;

  return (
    <div className="relative w-full h-full">
      {isEmpty ? (
        <div className="flex items-center justify-center h-full">
          <div className="flex flex-col items-center gap-3 text-white/20">
            <div className="w-16 h-16 rounded-2xl bg-white/[0.03] border border-white/[0.06] flex items-center justify-center">
              <svg
                width="32"
                height="32"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.5"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <circle cx="12" cy="12" r="3" />
                <circle cx="4" cy="6" r="2" />
                <circle cx="20" cy="6" r="2" />
                <circle cx="4" cy="18" r="2" />
                <circle cx="20" cy="18" r="2" />
                <line x1="9.5" y1="10.5" x2="5.5" y2="7.5" />
                <line x1="14.5" y1="10.5" x2="18.5" y2="7.5" />
                <line x1="9.5" y1="13.5" x2="5.5" y2="16.5" />
                <line x1="14.5" y1="13.5" x2="18.5" y2="16.5" />
              </svg>
            </div>
            <div className="text-center">
              <p className="text-sm font-medium text-white/30">No agents in constellation</p>
              <p className="text-xs text-white/15 mt-1">
                Agent hierarchy will appear here when agents are active
              </p>
            </div>
          </div>
        </div>
      ) : (
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          fitView
          fitViewOptions={{ padding: 0.2 }}
          minZoom={0.2}
          maxZoom={2}
          proOptions={{ hideAttribution: true }}
          className="constellation-flow"
        >
          <Background
            variant={BackgroundVariant.Dots}
            gap={24}
            size={1}
            color="rgba(255, 255, 255, 0.04)"
          />
          <Controls
            showInteractive={false}
            className="constellation-controls"
          />
          <MiniMap
            nodeColor={(node) => {
              if (node.type === "projectNode") return "rgba(6, 182, 212, 0.4)";
              const agentData = node.data as unknown as AgentNodeData;
              if (agentData.status === "active") return "rgba(6, 182, 212, 0.6)";
              if (agentData.status === "error") return "rgba(244, 63, 94, 0.6)";
              return "rgba(16, 185, 129, 0.4)";
            }}
            maskColor="rgba(0, 0, 0, 0.7)"
            className="constellation-minimap"
          />
        </ReactFlow>
      )}

      {/* Agent detail slide-over */}
      <AgentDetailPanel
        spanId={selectedSpan}
        onClose={() => setSelectedSpan(null)}
      />
    </div>
  );
}
