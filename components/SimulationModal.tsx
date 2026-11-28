"use client";

import { useState } from "react";
import { X, Play, RotateCcw, AlertTriangle, CheckCircle, Flame, Waves } from "lucide-react";
import { simulateSensor, resetSimulation } from "@/lib/api";

interface SimulationModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCompleted?: () => void;
}

const SCENARIOS = [
  {
    id: "LEAK_BURST_BLOCK_A",
    title: "Critical Pipe Burst (Block A)",
    category: "Severe Rupture",
    desc: "Pressure collapses below 1.8 Bar while flow surges to >140 L/min. Triggers immediate red alert.",
    icon: Flame,
    color: "border-red-500/50 bg-red-950/20 text-red-400",
  },
  {
    id: "PRESSURE_DROP_HOSTEL",
    title: "Night Fixture Seepage (Hostels)",
    category: "Minimum Night Flow",
    desc: "Continuous low-pressure draw during dormant hours (02:00-04:00). Flags suspected fixture leak.",
    icon: Waves,
    color: "border-yellow-500/50 bg-yellow-950/20 text-yellow-400",
  },
  {
    id: "LABS_WATER_HAMMER",
    title: "Water Hammer Surge (Laboratories)",
    category: "High Transient",
    desc: "Sudden pressure spike above 4.8 Bar due to rapid solenoid closure. Flags hydraulic shock warning.",
    icon: AlertTriangle,
    color: "border-amber-500/50 bg-amber-950/20 text-amber-400",
  },
  {
    id: "NORMAL",
    title: "Normal Steady Flow (All Zones)",
    category: "Baseline",
    desc: "Standard diurnal flow across all 7 zones with zero anomalies and optimal pressure.",
    icon: CheckCircle,
    color: "border-emerald-500/50 bg-emerald-950/20 text-emerald-400",
  },
];

export default function SimulationModal({
  isOpen,
  onClose,
  onCompleted,
}: SimulationModalProps) {
  const [selectedScenario, setSelectedScenario] = useState("LEAK_BURST_BLOCK_A");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleRun = async () => {
    setLoading(true);
    setMessage(null);
    try {
      const res = await simulateSensor(selectedScenario);
      setMessage(`Simulation scenario "${selectedScenario}" executed successfully.`);
      if (onCompleted) onCompleted();
      setTimeout(() => {
        setMessage(null);
        onClose();
      }, 1400);
    } catch (err: any) {
      setMessage(`Simulation error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    setLoading(true);
    setMessage(null);
    try {
      await resetSimulation();
      setMessage("Campus water distribution reset to nominal baseline.");
      if (onCompleted) onCompleted();
      setTimeout(() => {
        setMessage(null);
        onClose();
      }, 1200);
    } catch (err: any) {
      setMessage(`Reset error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fadeIn">
      <div className="w-full max-w-xl bg-[#0A142D] border border-[#1A2E66] rounded-2xl shadow-[0_0_50px_rgba(0,0,0,0.8)] overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-[#162B55] flex items-center justify-between bg-[#070D1E]/60">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-cyan-500/15 border border-cyan-500/30 text-[#00E5FF]">
              ⚡
            </div>
            <div>
              <h3 className="text-base font-bold text-white tracking-wide">
                Live Hydraulic Simulation Engine
              </h3>
              <p className="text-xs text-[#80DEEA]">
                Test AI leakage detection & automated valve actuation in real-time
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-[#162B55] transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-4">
          <div className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
            Select Demonstration Scenario:
          </div>

          <div className="grid grid-cols-1 gap-2.5">
            {SCENARIOS.map((s) => {
              const Icon = s.icon;
              const isSelected = selectedScenario === s.id;
              return (
                <div
                  key={s.id}
                  onClick={() => setSelectedScenario(s.id)}
                  className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                    isSelected
                      ? "border-[#00E5FF] bg-[#00E5FF]/10 shadow-[0_0_15px_rgba(0,229,255,0.2)]"
                      : "border-[#162B55] bg-[#0D1B3E] hover:border-[#1A2E66]"
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <div
                      className={`p-2 rounded-lg border shrink-0 mt-0.5 ${s.color}`}
                    >
                      <Icon className="w-4 h-4" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-bold text-white">
                          {s.title}
                        </span>
                        <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-[#162B55] text-[#80DEEA]">
                          {s.category}
                        </span>
                      </div>
                      <p className="text-xs text-slate-400 mt-1 line-clamp-2">
                        {s.desc}
                      </p>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {message && (
            <div className="p-3 rounded-lg bg-cyan-950/30 border border-cyan-500/40 text-cyan-300 text-xs font-medium text-center animate-fadeIn">
              {message}
            </div>
          )}

          <div className="text-[11px] text-[#546E7A] bg-[#070D1E] p-3 rounded-lg border border-[#162B55]">
            💡 <b>Live Demonstration Note:</b> Triggering a scenario synthesizes edge telemetry, recalculates hydraulic balance, runs the hybrid Isolation Forest, flags anomalies, and logs incidents in the database.
          </div>
        </div>

        {/* Footer Actions */}
        <div className="px-6 py-4 border-t border-[#162B55] bg-[#070D1E]/60 flex items-center justify-between gap-3">
          <button
            onClick={handleReset}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-[#0D1B3E] hover:bg-[#162B55] border border-[#1A2E66] text-slate-200 text-xs font-semibold transition-all active:scale-95 disabled:opacity-50"
          >
            <RotateCcw className="w-3.5 h-3.5 text-emerald-400" />
            <span>Reset Baseline</span>
          </button>

          <div className="flex items-center gap-2">
            <button
              onClick={onClose}
              disabled={loading}
              className="px-4 py-2.5 rounded-xl text-slate-300 hover:text-white text-xs font-medium transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={handleRun}
              disabled={loading}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-[#00E5FF] to-[#00B4D8] hover:from-[#00E5FF] hover:to-[#2979FF] text-black font-bold text-xs shadow-[0_0_20px_rgba(0,229,255,0.4)] transition-all active:scale-95 disabled:opacity-50"
            >
              <Play className="w-3.5 h-3.5 fill-black" />
              <span>{loading ? "Actuating..." : "🚀 START SIMULATION"}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
