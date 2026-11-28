"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import { fetchZones, controlValve, emergencyMasterShutdown } from "@/lib/api";
import { Zone } from "@/lib/types";
import { Gauge, ShieldAlert, CheckCircle2, RotateCcw, AlertTriangle } from "lucide-react";

export default function ValvesPage() {
  const [zones, setZones] = useState<Zone[]>([]);
  const [loading, setLoading] = useState(true);
  const [authMaster, setAuthMaster] = useState(false);
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  const [valvePositions, setValvePositions] = useState<{ [key: string]: number }>({});

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchZones();
      setZones(res.zones);
      const posMap: { [key: string]: number } = {};
      res.zones.forEach((z) => {
        posMap[`VALVE-${z.zone_id}`] = z.valve_position ?? 100;
      });
      setValvePositions(posMap);
    } catch (err) {
      console.error("Valves fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleActuate = async (
    valveId: string,
    action: "OPEN" | "CLOSE" | "THROTTLE",
    pos?: number
  ) => {
    const position = pos ?? (action === "OPEN" ? 100 : action === "CLOSE" ? 0 : 50);
    try {
      await controlValve(valveId, action, position);
      setActionMsg(`Valve ${valveId} actuated to ${action} (${position}%).`);
      loadData();
      setTimeout(() => setActionMsg(null), 3000);
    } catch (err: any) {
      setActionMsg(`Valve actuation error: ${err.message}`);
    }
  };

  const handleEmergencyShutdown = async () => {
    if (!authMaster) return;
    try {
      const res = await emergencyMasterShutdown("Chief_Engineer");
      setActionMsg(res.message);
      setAuthMaster(false);
      loadData();
    } catch (err: any) {
      setActionMsg(`Emergency cutoff failed: ${err.message}`);
    }
  };

  return (
    <DashboardShell
      title="Motorized Valve & Actuator Management"
      subtitle="Edge Actuation Controls, Safety Authorization Envelopes & Rapid Zone Isolation"
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* Emergency Campus Master Cutoff Card */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-red-950/40 via-[#0D1B3E] to-red-950/30 border-2 border-red-500 shadow-[0_0_30px_rgba(255,23,68,0.25)] space-y-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <div className="text-red-400 font-extrabold text-base tracking-wide flex items-center gap-2">
              <ShieldAlert className="w-5 h-5 text-red-500 animate-pulse" />
              <span>🚨 EMERGENCY CAMPUS MASTER ISOLATION</span>
            </div>
            <p className="text-xs text-red-200 mt-1 max-w-2xl">
              Overrides all 7 zone distribution lines and isolates primary intake manifold VALVE-MASTER immediately in case of severe campus-wide rupture.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row items-center gap-3 shrink-0 w-full sm:w-auto">
            <label className="flex items-center gap-2 text-xs text-red-200 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={authMaster}
                onChange={(e) => setAuthMaster(e.target.checked)}
                className="w-4 h-4 accent-red-500 cursor-pointer"
              />
              <span>Confirm Authorization</span>
            </label>

            <button
              onClick={handleEmergencyShutdown}
              disabled={!authMaster}
              className="w-full sm:w-auto px-5 py-2.5 rounded-xl bg-red-600 hover:bg-red-700 disabled:opacity-40 disabled:cursor-not-allowed text-white font-black text-xs shadow-[0_0_20px_rgba(255,23,68,0.5)] transition-all active:scale-95"
            >
              ⛔ ACTUATE MASTER SHUT-OFF
            </button>
          </div>
        </div>
      </div>

      {actionMsg && (
        <div className="p-3 rounded-lg bg-cyan-950/40 border border-cyan-500/40 text-cyan-300 text-xs font-semibold">
          {actionMsg}
        </div>
      )}

      {/* Motorized Valve Grid */}
      <div className="space-y-4">
        <h3 className="text-base font-bold text-white">
          🎛️ Motorized Isolation Valve Grid
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {zones.map((z) => {
            const vid = `VALVE-${z.zone_id}`;
            const currentPos = valvePositions[vid] ?? (z.valve_position ?? 100);
            const isClosed = z.valve_status === "CLOSED" || currentPos === 0;

            return (
              <div
                key={z.zone_id}
                className="aqua-card p-5 flex flex-col justify-between space-y-4"
              >
                <div>
                  <div className="flex items-center justify-between border-b border-[#162B55] pb-2.5 mb-3">
                    <div>
                      <h4 className="font-bold text-white text-sm">
                        Isolation Valve &bull; {z.short_name}
                      </h4>
                      <span className="text-[10px] font-mono text-[#00E5FF]">
                        ID: {vid} &bull; Zone: {z.zone_id}
                      </span>
                    </div>
                    <span
                      className={`px-2.5 py-0.5 rounded text-[11px] font-bold ${
                        isClosed
                          ? "bg-red-500/20 text-red-400 border border-red-500/40"
                          : "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40"
                      }`}
                    >
                      ● {isClosed ? "CLOSED (0%)" : `OPEN (${currentPos}%)`}
                    </span>
                  </div>

                  {/* Throttle Slider */}
                  <div className="space-y-1.5 text-xs">
                    <div className="flex justify-between">
                      <span className="text-slate-400">Position Throttle</span>
                      <b className="text-white">{currentPos}%</b>
                    </div>
                    <input
                      type="range"
                      min={0}
                      max={100}
                      step={5}
                      value={currentPos}
                      onChange={(e) =>
                        setValvePositions({
                          ...valvePositions,
                          [vid]: parseInt(e.target.value),
                        })
                      }
                      className="w-full accent-[#00E5FF] cursor-pointer"
                    />
                  </div>
                </div>

                {/* Quick Action Buttons */}
                <div className="grid grid-cols-3 gap-2 pt-2 border-t border-[#162B55]">
                  <button
                    onClick={() => handleActuate(vid, "OPEN", 100)}
                    className="py-1.5 rounded-lg bg-[#070D1E] hover:bg-emerald-950/40 border border-emerald-500/30 text-emerald-400 text-xs font-semibold transition-all active:scale-95"
                  >
                    Full Open (100%)
                  </button>
                  <button
                    onClick={() => handleActuate(vid, "CLOSE", 0)}
                    className="py-1.5 rounded-lg bg-[#070D1E] hover:bg-red-950/40 border border-red-500/30 text-red-400 text-xs font-semibold transition-all active:scale-95"
                  >
                    Full Close (0%)
                  </button>
                  <button
                    onClick={() => handleActuate(vid, "THROTTLE", currentPos)}
                    className="py-1.5 rounded-lg bg-[#00E5FF]/15 hover:bg-[#00E5FF]/25 border border-[#00E5FF]/40 text-[#00E5FF] text-xs font-semibold transition-all active:scale-95"
                  >
                    Apply {currentPos}%
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </DashboardShell>
  );
}
