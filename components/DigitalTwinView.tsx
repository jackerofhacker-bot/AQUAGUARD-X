"use client";

import { useState } from "react";
import { DigitalTwinNode, DigitalTwinEdge } from "@/lib/types";

interface DigitalTwinViewProps {
  nodes: DigitalTwinNode[];
  edges: DigitalTwinEdge[];
  onSelectNode?: (nodeId: string) => void;
  selectedNodeId?: string;
}

export default function DigitalTwinView({
  nodes,
  edges,
  onSelectNode,
  selectedNodeId,
}: DigitalTwinViewProps) {
  const [hoveredNode, setHoveredNode] = useState<DigitalTwinNode | null>(null);

  const nodeMap = new Map(nodes.map((n) => [n.id, n]));

  return (
    <div className="relative w-full h-[520px] bg-[#070D1E] rounded-xl border border-[#162B55] overflow-hidden select-none">
      {/* Background Grid Pattern */}
      <div
        className="absolute inset-0 opacity-15 pointer-events-none"
        style={{
          backgroundImage:
            "radial-gradient(#00E5FF 1px, transparent 1px), radial-gradient(#1A2E66 1px, #070D1E 1px)",
          backgroundSize: "32px 32px",
          backgroundPosition: "0 0, 16px 16px",
        }}
      />

      {/* SVG Pipeline Canvas */}
      <svg
        className="w-full h-full"
        viewBox="0 0 620 540"
        preserveAspectRatio="xMidYMid meet"
      >
        <defs>
          <linearGradient id="primaryPipe" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00E5FF" stopOpacity="0.8" />
            <stop offset="100%" stopColor="#2979FF" stopOpacity="0.8" />
          </linearGradient>
          <linearGradient id="rupturePipe" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#FF1744" stopOpacity="0.9" />
            <stop offset="100%" stopColor="#FF5252" stopOpacity="0.9" />
          </linearGradient>
          <filter id="glowCyan" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="3" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
          </filter>
          <filter id="glowRed" x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="5" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
          </filter>
        </defs>

        {/* Pipeline Edges */}
        {edges.map((edge, idx) => {
          const fromNode = nodeMap.get(edge.from);
          const toNode = nodeMap.get(edge.to);
          if (!fromNode || !toNode) return null;

          const isLeaking = edge.has_leak;

          return (
            <g key={`edge-${idx}`}>
              {/* Outer Glow Line */}
              <line
                x1={fromNode.x}
                y1={fromNode.y}
                x2={toNode.x}
                y2={toNode.y}
                stroke={isLeaking ? "#FF1744" : edge.is_primary ? "#00E5FF" : "#1E40AF"}
                strokeWidth={isLeaking ? 6 : edge.is_primary ? 4 : 2}
                strokeOpacity={isLeaking ? 0.9 : 0.6}
                strokeDasharray={isLeaking ? "6,4" : "none"}
                filter={isLeaking ? "url(#glowRed)" : "none"}
              />

              {/* Animated Flow Dot */}
              <circle r={isLeaking ? 3.5 : 2.5} fill={isLeaking ? "#FFD600" : "#00FFC2"}>
                <animateMotion
                  path={`M ${fromNode.x} ${fromNode.y} L ${toNode.x} ${toNode.y}`}
                  dur={isLeaking ? "1.2s" : "3s"}
                  repeatCount="indefinite"
                />
              </circle>
            </g>
          );
        })}

        {/* Topological Nodes */}
        {nodes.map((node) => {
          const isSelected = selectedNodeId === node.id;
          const isMaster = node.type === "MASTER";
          const isLeaking = node.is_leaking || node.status === "CRITICAL";
          const isWarning = node.status === "WARNING";

          const nodeColor = isLeaking
            ? "#FF1744"
            : isWarning
            ? "#FFD600"
            : isMaster
            ? "#2979FF"
            : "#00E676";

          return (
            <g
              key={node.id}
              className="cursor-pointer transition-transform"
              onClick={() => onSelectNode && onSelectNode(node.id)}
              onMouseEnter={() => setHoveredNode(node)}
              onMouseLeave={() => setHoveredNode(null)}
            >
              {/* Pulsing Rupture Halo */}
              {isLeaking && (
                <circle
                  cx={node.x}
                  cy={node.y}
                  r={32}
                  fill="rgba(255, 23, 68, 0.25)"
                  className="animate-pulse"
                />
              )}

              {/* Selection Halo */}
              {isSelected && (
                <circle
                  cx={node.x}
                  cy={node.y}
                  r={isMaster ? 26 : 22}
                  fill="none"
                  stroke="#00E5FF"
                  strokeWidth="2.5"
                  strokeDasharray="4,2"
                />
              )}

              {/* Main Node Circle */}
              <circle
                cx={node.x}
                cy={node.y}
                r={isMaster ? 18 : 14}
                fill={nodeColor}
                stroke="#FFFFFF"
                strokeWidth={isMaster ? 3 : 2}
                filter={isLeaking ? "url(#glowRed)" : "url(#glowCyan)"}
              />

              {/* Center icon / dot */}
              <circle
                cx={node.x}
                cy={node.y}
                r={isMaster ? 6 : 4}
                fill="#070D1E"
              />

              {/* Node Label */}
              <text
                x={node.x}
                y={node.y + (isMaster ? 30 : 25)}
                textAnchor="middle"
                fill="#E0F7FA"
                fontSize="11"
                fontWeight="700"
                fontFamily="Inter, sans-serif"
                className="pointer-events-none drop-shadow"
              >
                {node.short_name || node.name}
              </text>

              <text
                x={node.x}
                y={node.y + (isMaster ? 42 : 36)}
                textAnchor="middle"
                fill={nodeColor}
                fontSize="9"
                fontWeight="600"
                fontFamily="Inter, sans-serif"
                className="pointer-events-none"
              >
                {node.flow_lpm?.toFixed(1)} L/m &bull; {node.pressure_bar?.toFixed(2)} Bar
              </text>
            </g>
          );
        })}
      </svg>

      {/* Floating Inspector Card for Hovered or Selected Node */}
      {hoveredNode && (
        <div className="absolute top-4 right-4 z-20 w-64 p-3.5 rounded-xl bg-[#0D1B3E]/95 border border-[#00E5FF]/40 backdrop-blur-md shadow-2xl animate-fadeIn text-xs pointer-events-none">
          <div className="flex items-center justify-between border-b border-[#162B55] pb-2 mb-2">
            <span className="font-bold text-white text-sm">
              {hoveredNode.name}
            </span>
            <span
              className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                hoveredNode.status === "CRITICAL"
                  ? "bg-red-500/20 text-red-400 border border-red-500/40"
                  : hoveredNode.status === "WARNING"
                  ? "bg-yellow-500/20 text-yellow-400 border border-yellow-500/40"
                  : "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40"
              }`}
            >
              {hoveredNode.status}
            </span>
          </div>

          <div className="space-y-1.5 text-slate-300">
            <div className="flex justify-between">
              <span className="text-slate-400">Current Flow:</span>
              <b className="text-white">{hoveredNode.flow_lpm?.toFixed(1)} L/min</b>
            </div>
            {hoveredNode.base_flow_lpm && (
              <div className="flex justify-between">
                <span className="text-slate-400">Nominal Flow:</span>
                <span>{hoveredNode.base_flow_lpm} L/min</span>
              </div>
            )}
            <div className="flex justify-between">
              <span className="text-slate-400">Pressure:</span>
              <b className="text-white">{hoveredNode.pressure_bar?.toFixed(2)} Bar</b>
            </div>
            {hoveredNode.valve_id && (
              <div className="flex justify-between">
                <span className="text-slate-400">Isolation Valve:</span>
                <span className="text-[#00FFC2]">
                  {hoveredNode.valve_status || "OPEN"} ({hoveredNode.valve_position ?? 100}%)
                </span>
              </div>
            )}
            {hoveredNode.is_leaking && hoveredNode.leak_loss_lpm ? (
              <div className="pt-1.5 border-t border-red-500/30 text-red-400 font-bold flex justify-between">
                <span>Active Water Loss:</span>
                <span>{hoveredNode.leak_loss_lpm} L/min</span>
              </div>
            ) : null}
          </div>
        </div>
      )}

      {/* Legend */}
      <div className="absolute bottom-3 left-3 bg-[#0D1B3E]/90 border border-[#162B55] rounded-lg p-2.5 flex items-center gap-4 text-[10px] text-slate-300 backdrop-blur-sm">
        <div className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-[#00E676]" />
          <span>Optimal</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-[#FFD600]" />
          <span>Warning</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-[#FF1744] animate-ping" />
          <span>Rupture Leak</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-[#2979FF]" />
          <span>Central Reservoir</span>
        </div>
      </div>
    </div>
  );
}
