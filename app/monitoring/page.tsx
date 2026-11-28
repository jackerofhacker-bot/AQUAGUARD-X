"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import DigitalTwinView from "@/components/DigitalTwinView";
import { fetchMonitoring } from "@/lib/api";
import { Zone, DigitalTwinNode, DigitalTwinEdge, AlertItem } from "@/lib/types";
import { Activity, AlertTriangle, Droplets, Gauge, ShieldAlert } from "lucide-react";

export default function LiveMonitoringPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<{
    zones: Zone[];
    active_incidents: AlertItem[];
    digital_twin: {
      master: any;
      nodes: DigitalTwinNode[];
      edges: DigitalTwinEdge[];
    };
  } | null>(null);
  const [selectedZoneId, setSelectedZoneId] = useState<string>("BLK-A");

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchMonitoring();
      setData(res);
      if (res.zones.length > 0 && !selectedZoneId) {
        setSelectedZoneId(res.zones[0].zone_id);
      }
    } catch (err) {
      console.error("Monitoring fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 12000);
    return () => clearInterval(interval);
  }, []);

  const zones = data?.zones || [];
  const nodes = data?.digital_twin?.nodes || [];
  const edges = data?.digital_twin?.edges || [];
  const activeIncidents = data?.active_incidents || [];

  const selectedZone = zones.find((z) => z.zone_id === selectedZoneId) || zones[0];
  const activeLeak = activeIncidents.find((i) => i.zone_id === selectedZoneId);

  return (
    <DashboardShell
      title="Live Pipeline Telemetry & Digital Twin"
      subtitle="Sub-second Ingestion from Ultrasonic Flow Meters & Piezoelectric Transducers"
      activeAlerts={activeIncidents.length}
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* Alert Banner if Active Leaks */}
      {activeIncidents.length > 0 && (
        <div className="p-4 rounded-xl border border-red-500 bg-red-950/30 shadow-[0_0_20px_rgba(255,23,68,0.25)] flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-2xl animate-bounce">🚨</span>
            <div>
              <div className="font-bold text-red-400 text-sm">
                HYDRAULIC ANOMALY IN PROGRESS:
              </div>
              <div className="text-xs text-white">
                Rupture detected in:{" "}
                <b>{activeIncidents.map((i) => i.short_name || i.zone_id).join(", ")}</b>
              </div>
            </div>
          </div>
          <span className="text-xs font-semibold px-3 py-1 rounded bg-red-500/20 text-red-300 border border-red-500/40">
            Pulsing Red in Digital Twin
          </span>
        </div>
      )}

      {/* Main Grid: Digital Twin Canvas + Selected Zone Gauges */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Digital Twin 2D Topological Map */}
        <div className="lg:col-span-2 aqua-card p-6 flex flex-col justify-between">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-base font-bold text-white tracking-wide">
                Campus Pipeline Topological Twin
              </h3>
              <p className="text-xs text-[#80DEEA]">
                Click any node to inspect telemetry, pressure gradient & isolation actuator
              </p>
            </div>
            <span className="text-xs text-[#00FFC2] font-mono">2D SCADA View</span>
          </div>

          <DigitalTwinView
            nodes={nodes}
            edges={edges}
            selectedNodeId={selectedZoneId}
            onSelectNode={(zid) => setSelectedZoneId(zid)}
          />
        </div>

        {/* Selected Zone Deep Diagnostic Inspector */}
        <div className="aqua-card p-6 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between border-b border-[#162B55] pb-3 mb-3">
              <div>
                <span className="text-[10px] font-bold text-[#80DEEA] uppercase">
                  Target Zone Diagnostic
                </span>
                <h3 className="text-lg font-bold text-white">
                  {selectedZone?.name || selectedZoneId}
                </h3>
              </div>
              <span
                className={`px-2.5 py-1 rounded text-xs font-bold ${
                  selectedZone?.status === "CRITICAL"
                    ? "bg-red-500/20 text-red-400 border border-red-500"
                    : selectedZone?.status === "WARNING"
                    ? "bg-yellow-500/20 text-yellow-400 border border-yellow-500"
                    : "bg-emerald-500/20 text-emerald-400 border border-emerald-500"
                }`}
              >
                ● {selectedZone?.status || "NORMAL"}
              </span>
            </div>

            {/* Gauges */}
            <div className="space-y-4">
              {/* Flow Rate Gauge */}
              <div className="p-4 rounded-xl bg-[#070D1E] border border-[#162B55]">
                <div className="flex justify-between items-center text-xs mb-1">
                  <span className="text-[#80DEEA] font-semibold">Flow Rate</span>
                  <span className="text-slate-400">
                    Nominal: {selectedZone?.base_flow_lpm} L/min
                  </span>
                </div>
                <div className="text-2xl font-black text-white">
                  {selectedZone?.current_flow_lpm?.toFixed(1)}{" "}
                  <span className="text-xs font-medium text-[#00E5FF]">L/min</span>
                </div>
                {/* Progress bar */}
                <div className="w-full bg-[#162B55] h-2 rounded-full mt-2 overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 ${
                      (selectedZone?.current_flow_lpm ?? 0) > (selectedZone?.base_flow_lpm ?? 1) * 1.3
                        ? "bg-red-500"
                        : "bg-[#00E5FF]"
                    }`}
                    style={{
                      width: `${Math.min(
                        100,
                        ((selectedZone?.current_flow_lpm ?? 0) /
                          Math.max(1, (selectedZone?.base_flow_lpm ?? 1) * 1.5)) *
                          100
                      )}%`,
                    }}
                  />
                </div>
              </div>

              {/* Pipeline Pressure Gauge */}
              <div className="p-4 rounded-xl bg-[#070D1E] border border-[#162B55]">
                <div className="flex justify-between items-center text-xs mb-1">
                  <span className="text-[#80DEEA] font-semibold">Pipeline Pressure</span>
                  <span className="text-slate-400">
                    Nominal: {selectedZone?.nominal_pressure_bar} Bar
                  </span>
                </div>
                <div className="text-2xl font-black text-white">
                  {selectedZone?.current_pressure_bar?.toFixed(2)}{" "}
                  <span className="text-xs font-medium text-[#00FFC2]">Bar</span>
                </div>
                {/* Progress bar */}
                <div className="w-full bg-[#162B55] h-2 rounded-full mt-2 overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 ${
                      (selectedZone?.current_pressure_bar ?? 0) < 2.0
                        ? "bg-red-500"
                        : (selectedZone?.current_pressure_bar ?? 0) < 2.8
                        ? "bg-yellow-400"
                        : "bg-[#00FFC2]"
                    }`}
                    style={{
                      width: `${Math.min(
                        100,
                        ((selectedZone?.current_pressure_bar ?? 0) / 5.0) * 100
                      )}%`,
                    }}
                  />
                </div>
              </div>

              {/* Valve Telemetry */}
              <div className="p-4 rounded-xl bg-[#070D1E] border border-[#162B55] text-xs space-y-2">
                <div className="flex justify-between">
                  <span className="text-slate-400">Actuator Status:</span>
                  <b className="text-white">
                    {selectedZone?.valve_status || "OPEN"} ({selectedZone?.valve_position ?? 100}%)
                  </b>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Category:</span>
                  <span className="text-[#80DEEA]">{selectedZone?.category}</span>
                </div>
                {activeLeak && (
                  <div className="pt-2 border-t border-red-500/30 text-red-400 font-bold flex justify-between">
                    <span>Active Loss:</span>
                    <span>{activeLeak.flow_loss_rate_lpm} L/min</span>
                  </div>
                )}
              </div>
            </div>
          </div>

          <button
            onClick={() => {
              const el = document.getElementById("zone-selector");
              if (el) el.scrollIntoView({ behavior: "smooth" });
            }}
            className="w-full py-2 rounded-lg bg-[#162B55] hover:bg-[#1A2E66] text-xs font-semibold text-slate-200 transition-colors"
          >
            Switch Selected Zone
          </button>
        </div>
      </div>

      {/* Campus Matrix */}
      <div id="zone-selector" className="aqua-card p-6">
        <h3 className="text-base font-bold text-white mb-4">
          Full Campus Zone Telemetry Matrix
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {zones.map((z) => (
            <div
              key={z.zone_id}
              onClick={() => setSelectedZoneId(z.zone_id)}
              className={`p-4 rounded-xl border cursor-pointer transition-all ${
                selectedZoneId === z.zone_id
                  ? "border-[#00E5FF] bg-[#00E5FF]/10 shadow-[0_0_15px_rgba(0,229,255,0.2)]"
                  : "border-[#162B55] bg-[#070D1E] hover:border-[#1A2E66]"
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="font-bold text-white text-xs">{z.short_name}</span>
                <span
                  className={`text-[9px] font-bold px-1.5 py-0.5 rounded ${
                    z.status === "CRITICAL"
                      ? "bg-red-500 text-white"
                      : z.status === "WARNING"
                      ? "bg-yellow-400 text-black"
                      : "bg-emerald-500/20 text-emerald-400"
                  }`}
                >
                  {z.status}
                </span>
              </div>
              <div className="text-[11px] text-slate-300">
                {z.current_flow_lpm.toFixed(1)} L/min &bull; {z.current_pressure_bar.toFixed(2)} Bar
              </div>
            </div>
          ))}
        </div>
      </div>
    </DashboardShell>
  );
}
