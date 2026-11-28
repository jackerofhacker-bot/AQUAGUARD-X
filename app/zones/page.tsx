"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import { fetchZones, controlValve } from "@/lib/api";
import { Zone } from "@/lib/types";
import { Building2, Droplet, Gauge, ShieldAlert, CheckCircle, Sliders } from "lucide-react";

export default function BuildingZonesPage() {
  const [zones, setZones] = useState<Zone[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("All");
  const [loading, setLoading] = useState(true);
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchZones();
      setZones(res.zones);
    } catch (err) {
      console.error("Zones fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleValveToggle = async (zone: Zone, action: "OPEN" | "CLOSE") => {
    try {
      const valveId = `VALVE-${zone.zone_id}`;
      await controlValve(valveId, action, action === "OPEN" ? 100 : 0);
      setActionMsg(`Valve for ${zone.short_name} set to ${action}.`);
      loadData();
      setTimeout(() => setActionMsg(null), 3000);
    } catch (err: any) {
      setActionMsg(`Error actuating valve: ${err.message}`);
    }
  };

  const categories = [
    "All",
    "Academic",
    "Residential",
    "High-Precision Research",
    "Study & Common",
    "Commercial Services",
  ];

  const filteredZones =
    selectedCategory === "All"
      ? zones
      : zones.filter((z) => z.category === selectedCategory);

  return (
    <DashboardShell
      title="Campus Building Zone Management"
      subtitle="Comprehensive Hydraulic Monitoring across Academic, Research, Residential & Auxiliary Sectors"
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* Sector Category Filter Bar */}
      <div className="flex flex-wrap items-center gap-2 border-b border-[#162B55] pb-4">
        <span className="text-xs text-slate-400 font-semibold mr-2">Filter Sector:</span>
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              selectedCategory === cat
                ? "bg-[#00E5FF] text-black font-bold shadow-[0_0_15px_rgba(0,229,255,0.3)]"
                : "bg-[#0D1B3E] text-slate-300 hover:text-white border border-[#1A2E66]"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {actionMsg && (
        <div className="p-3 rounded-lg bg-cyan-950/40 border border-cyan-500/40 text-cyan-300 text-xs font-semibold">
          {actionMsg}
        </div>
      )}

      {/* Zone Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredZones.map((z) => {
          const isCrit = z.status === "CRITICAL";
          const isWarn = z.status === "WARNING";
          return (
            <div
              key={z.zone_id}
              className={`aqua-card p-6 flex flex-col justify-between space-y-4 ${
                isCrit
                  ? "border-red-500/70 shadow-[0_0_20px_rgba(255,23,68,0.25)]"
                  : isWarn
                  ? "border-yellow-500/70 shadow-[0_0_20px_rgba(255,214,0,0.15)]"
                  : "border-[#1A2E66]"
              }`}
            >
              <div>
                <div className="flex items-start justify-between gap-2 border-b border-[#162B55] pb-3 mb-3">
                  <div>
                    <span className="text-[10px] font-mono font-bold text-[#00E5FF]">
                      {z.zone_id}
                    </span>
                    <h3 className="text-base font-bold text-white">{z.name}</h3>
                    <span className="text-[11px] text-[#80DEEA] font-medium">
                      {z.category}
                    </span>
                  </div>
                  <span
                    className={`px-2.5 py-1 rounded text-xs font-bold ${
                      isCrit
                        ? "bg-red-500 text-white animate-pulse"
                        : isWarn
                        ? "bg-yellow-400 text-black"
                        : "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40"
                    }`}
                  >
                    ● {z.status}
                  </span>
                </div>

                {/* Telemetry Metrics */}
                <div className="grid grid-cols-2 gap-3 text-xs mb-3">
                  <div className="p-2.5 rounded-lg bg-[#070D1E] border border-[#162B55]">
                    <span className="text-[10px] text-slate-400">Current Flow</span>
                    <div className="text-lg font-black text-white">
                      {z.current_flow_lpm.toFixed(1)}{" "}
                      <span className="text-[10px] font-normal text-slate-400">L/m</span>
                    </div>
                    <span className="text-[10px] text-slate-500">
                      Base: {z.base_flow_lpm} L/m
                    </span>
                  </div>

                  <div className="p-2.5 rounded-lg bg-[#070D1E] border border-[#162B55]">
                    <span className="text-[10px] text-slate-400">Pressure</span>
                    <div className="text-lg font-black text-[#00FFC2]">
                      {z.current_pressure_bar.toFixed(2)}{" "}
                      <span className="text-[10px] font-normal text-slate-400">Bar</span>
                    </div>
                    <span className="text-[10px] text-slate-500">
                      Nominal: {z.nominal_pressure_bar} Bar
                    </span>
                  </div>
                </div>

                <div className="text-[11px] text-slate-400 flex items-center justify-between">
                  <span>Valve: {z.valve_status || "OPEN"} ({z.valve_position ?? 100}%)</span>
                  <span className="text-[#00E5FF]">Actuator: VALVE-{z.zone_id}</span>
                </div>
              </div>

              {/* Localized Valve Actuation Actions */}
              <div className="pt-3 border-t border-[#162B55] flex items-center gap-2">
                <button
                  onClick={() => handleValveToggle(z, "OPEN")}
                  className="flex-1 py-1.5 rounded-lg bg-[#070D1E] hover:bg-[#162B55] border border-emerald-500/40 text-emerald-400 text-xs font-semibold transition-all active:scale-95"
                >
                  Open Valve
                </button>
                <button
                  onClick={() => handleValveToggle(z, "CLOSE")}
                  className="flex-1 py-1.5 rounded-lg bg-[#070D1E] hover:bg-red-950/40 border border-red-500/40 text-red-400 text-xs font-semibold transition-all active:scale-95"
                >
                  Isolate Line
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </DashboardShell>
  );
}
