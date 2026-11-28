"use client";

import { useState, useEffect } from "react";
import DashboardShell from "@/components/DashboardShell";
import { detectLeakage, fetchZones, fetchAlerts } from "@/lib/api";
import { AnomalyDetectionResult, Zone, AlertItem } from "@/lib/types";
import { ShieldAlert, AlertTriangle, CheckCircle, Flame, Cpu, Gauge, Zap } from "lucide-react";

export default function AIDetectionPage() {
  const [zones, setZones] = useState<Zone[]>([]);
  const [selectedZone, setSelectedZone] = useState<string>("BLK-A");
  const [flowRate, setFlowRate] = useState<number>(65.0);
  const [pressure, setPressure] = useState<number>(3.8);
  const [simHour, setSimHour] = useState<number>(14);

  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<AnomalyDetectionResult | null>(null);
  const [incidents, setIncidents] = useState<AlertItem[]>([]);

  useEffect(() => {
    fetchZones().then((res) => {
      setZones(res.zones);
      if (res.zones.length > 0) {
        setSelectedZone(res.zones[0].zone_id);
        setFlowRate(res.zones[0].base_flow_lpm);
        setPressure(res.zones[0].nominal_pressure_bar);
      }
    });
    fetchAlerts().then((res) => setIncidents(res.alerts));
  }, []);

  const handleZoneChange = (zid: string) => {
    setSelectedZone(zid);
    const z = zones.find((item) => item.zone_id === zid);
    if (z) {
      setFlowRate(z.base_flow_lpm);
      setPressure(z.nominal_pressure_bar);
    }
  };

  const runEvaluation = async () => {
    setLoading(true);
    try {
      const res = await detectLeakage(selectedZone, flowRate, pressure, simHour);
      setResult(res);
    } catch (err) {
      console.error("Evaluation error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runEvaluation();
  }, [selectedZone, flowRate, pressure, simHour]);

  const score = result?.anomaly_score ?? 0.15;
  const sev = result?.severity ?? "NORMAL";
  const statusText = result?.leak_status ?? "NORMAL";

  const badgeColor =
    sev === "CRITICAL"
      ? "text-red-400 bg-red-950/40 border-red-500 shadow-[0_0_20px_rgba(255,23,68,0.3)]"
      : sev === "WARNING"
      ? "text-yellow-400 bg-yellow-950/40 border-yellow-500 shadow-[0_0_20px_rgba(255,214,0,0.2)]"
      : "text-emerald-400 bg-emerald-950/40 border-emerald-500 shadow-[0_0_20px_rgba(0,230,118,0.2)]";

  return (
    <DashboardShell
      title="AI Anomaly & Leakage Detection Engine"
      subtitle="Multi-Variate Isolation Forest + Hydraulic Pressure-Flow Differential Analysis"
      activeAlerts={sev === "CRITICAL" ? 1 : 0}
      systemHealth={sev === "CRITICAL" ? 75 : 100}
    >
      {/* Engine Status Banner */}
      <div className="p-4 rounded-xl border border-[#00E5FF]/40 bg-[#00E5FF]/10 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2">
          <Cpu className="w-4 h-4 text-[#00E5FF]" />
          <span className="text-[#80DEEA]">ACTIVE INFERENCE ENGINE:</span>
          <b className="text-white">Scikit-Learn IsolationForest & Physics Correlation</b>
        </div>
        <span className="text-[#00FFC2] font-semibold flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-[#00FFC2] animate-pulse" />
          PHYSICS-INFORMED HYDRAULIC VALIDATION ACTIVE
        </span>
      </div>

      {/* Main Grid: Interactive Sandbox Controls & Diagnosis Output */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Interactive Sliders */}
        <div className="lg:col-span-5 aqua-card p-6 space-y-5">
          <div className="border-b border-[#162B55] pb-3">
            <h3 className="text-base font-bold text-white tracking-wide">
              🔬 Interactive AI Sandbox
            </h3>
            <p className="text-xs text-[#80DEEA]">
              Adjust flow rate, pressure, and diurnal hour to evaluate AI classification
            </p>
          </div>

          {/* Zone Selector */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Target Campus Zone</label>
            <select
              value={selectedZone}
              onChange={(e) => handleZoneChange(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[#070D1E] border border-[#162B55] text-white text-xs focus:outline-none focus:border-[#00E5FF]"
            >
              {zones.map((z) => (
                <option key={z.zone_id} value={z.zone_id}>
                  {z.name} ({z.category})
                </option>
              ))}
            </select>
          </div>

          {/* Flow Rate Slider */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-300">Flow Rate</span>
              <b className="text-[#00E5FF]">{flowRate.toFixed(1)} L/min</b>
            </div>
            <input
              type="range"
              min={0}
              max={220}
              step={1}
              value={flowRate}
              onChange={(e) => setFlowRate(parseFloat(e.target.value))}
              className="w-full accent-[#00E5FF] cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>0 L/min</span>
              <span>110 L/min</span>
              <span>220 L/min</span>
            </div>
          </div>

          {/* Pipeline Pressure Slider */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-300">Pipeline Pressure</span>
              <b className="text-[#00FFC2]">{pressure.toFixed(2)} Bar</b>
            </div>
            <input
              type="range"
              min={0.2}
              max={6.0}
              step={0.1}
              value={pressure}
              onChange={(e) => setPressure(parseFloat(e.target.value))}
              className="w-full accent-[#00FFC2] cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>0.2 Bar (Collapse)</span>
              <span>3.5 Bar (Nominal)</span>
              <span>6.0 Bar (Hammer)</span>
            </div>
          </div>

          {/* Simulated Hour Slider */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-300">Simulated Hour of Day</span>
              <b className="text-white">{simHour}:00 hrs</b>
            </div>
            <input
              type="range"
              min={0}
              max={23}
              step={1}
              value={simHour}
              onChange={(e) => setSimHour(parseInt(e.target.value))}
              className="w-full accent-cyan-400 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>00:00 (Night MNF)</span>
              <span>12:00 (Peak)</span>
              <span>23:00</span>
            </div>
          </div>

          {/* Quick Presets */}
          <div className="pt-2 border-t border-[#162B55] space-y-2">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
              Quick Test Presets:
            </span>
            <div className="grid grid-cols-3 gap-2">
              <button
                onClick={() => {
                  setFlowRate(62.0);
                  setPressure(3.8);
                }}
                className="py-1.5 rounded-lg bg-[#070D1E] hover:bg-[#162B55] text-[11px] text-emerald-400 border border-emerald-500/30 font-medium"
              >
                Nominal Flow
              </button>
              <button
                onClick={() => {
                  setFlowRate(145.0);
                  setPressure(1.6);
                }}
                className="py-1.5 rounded-lg bg-[#070D1E] hover:bg-[#162B55] text-[11px] text-red-400 border border-red-500/30 font-medium"
              >
                Pipe Rupture
              </button>
              <button
                onClick={() => {
                  setFlowRate(38.0);
                  setPressure(2.1);
                  setSimHour(3);
                }}
                className="py-1.5 rounded-lg bg-[#070D1E] hover:bg-[#162B55] text-[11px] text-yellow-400 border border-yellow-500/30 font-medium"
              >
                Night Seepage
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: AI Diagnosis Result */}
        <div className="lg:col-span-7 space-y-6">
          {/* Classification & Anomaly Gauge */}
          <div className="aqua-card p-6">
            <div className="flex flex-col sm:flex-row items-center justify-between gap-6">
              {/* Score Meter */}
              <div className="text-center sm:text-left space-y-2">
                <span className="text-xs font-bold text-[#80DEEA] uppercase tracking-wider">
                  AI Isolation Score Index
                </span>
                <div className="text-5xl font-black text-white tracking-tight">
                  {score.toFixed(2)}
                  <span className="text-sm font-semibold text-slate-400 ml-1">/ 1.00</span>
                </div>
                <div className="text-xs text-slate-400">
                  Threshold for Alert: <b>0.85+</b>
                </div>
              </div>

              {/* Classification Pill */}
              <div className={`p-4 rounded-xl border text-center ${badgeColor}`}>
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-300">
                  Classification
                </div>
                <div className="text-xl font-extrabold mt-1">{statusText}</div>
                <div className="text-xs font-semibold mt-0.5">Severity: {sev}</div>
              </div>
            </div>

            {/* Score Bar */}
            <div className="w-full bg-[#162B55] h-3 rounded-full mt-6 overflow-hidden">
              <div
                className={`h-full transition-all duration-500 ${
                  score > 0.85
                    ? "bg-red-500"
                    : score > 0.65
                    ? "bg-yellow-400"
                    : "bg-emerald-400"
                }`}
                style={{ width: `${Math.min(100, score * 100)}%` }}
              />
            </div>
          </div>

          {/* AI Root-Cause Diagnostic & Recommendation */}
          <div className="aqua-card p-6 space-y-4">
            <div>
              <div className="text-xs font-bold text-[#00E5FF] uppercase tracking-wider flex items-center gap-2">
                <Zap className="w-4 h-4 text-[#00E5FF]" />
                <span>AI Root-Cause Inference & Explanation</span>
              </div>
              <p className="text-sm text-white mt-2 leading-relaxed bg-[#070D1E]/80 p-3.5 rounded-xl border border-[#162B55]">
                {result?.explanation || "Awaiting sensor evaluation..."}
              </p>
            </div>

            <div className="pt-2 border-t border-[#162B55]">
              <div className="text-xs font-bold text-[#00FFC2] uppercase tracking-wider flex items-center gap-2">
                <CheckCircle className="w-4 h-4 text-[#00FFC2]" />
                <span>Recommended Corrective Action (SOP)</span>
              </div>
              <p className="text-xs text-slate-200 mt-2 leading-relaxed bg-[#070D1E]/80 p-3.5 rounded-xl border border-[#162B55]">
                {result?.recommendation || "Follow nominal campus protocol."}
              </p>
            </div>

            {/* Differential Metrics */}
            <div className="pt-3 border-t border-[#162B55] grid grid-cols-3 gap-3 text-center text-xs">
              <div className="p-2.5 rounded-lg bg-[#070D1E]">
                <div className="text-slate-400 text-[10px]">Pressure Drop</div>
                <b className="text-white">
                  {result?.pressure_drop_bar?.toFixed(2) ?? "0.00"} Bar
                </b>
              </div>
              <div className="p-2.5 rounded-lg bg-[#070D1E]">
                <div className="text-slate-400 text-[10px]">Surge Ratio</div>
                <b className="text-[#00E5FF]">
                  {result?.flow_surge_pct ? `${result.flow_surge_pct.toFixed(0)}%` : "0%"}
                </b>
              </div>
              <div className="p-2.5 rounded-lg bg-[#070D1E]">
                <div className="text-slate-400 text-[10px]">Target Actuator</div>
                <b className="text-[#00FFC2]">{result?.valve_id || "VALVE-BLK-A"}</b>
              </div>
            </div>
          </div>
        </div>
      </div>
    </DashboardShell>
  );
}
