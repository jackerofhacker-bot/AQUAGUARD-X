"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import { fetchSettings, updateSettings } from "@/lib/api";
import { Sliders, DollarSign, Database, UserCheck, CheckCircle } from "lucide-react";

export default function SettingsPage() {
  const [settings, setSettings] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);

  // Form states
  const [pDropWarn, setPDropWarn] = useState(0.65);
  const [pDropCrit, setPDropCrit] = useState(1.40);
  const [flowSurge, setFlowSurge] = useState(135);
  const [nightFlow, setNightFlow] = useState(15.0);

  const [tariff, setTariff] = useState(58.5);
  const [pumpingEnergy, setPumpingEnergy] = useState(0.45);
  const [co2Factor, setCo2Factor] = useState(0.82);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchSettings();
      setSettings(res);
      if (res.thresholds) {
        setPDropWarn(res.thresholds.pressure_drop_threshold_bar || 0.65);
        setPDropCrit(res.thresholds.pressure_critical_drop_bar || 1.4);
        setFlowSurge((res.thresholds.surge_ratio_threshold || 1.35) * 100);
        setNightFlow(res.thresholds.night_flow_threshold_lpm || 15.0);
      }
      if (res.tariffs) {
        setTariff(res.tariffs.water_cost_per_kl || 58.5);
        setPumpingEnergy(res.tariffs.pumping_energy_per_kl_kwh || 0.45);
        setCo2Factor(res.tariffs.co2_per_kwh_kg || 0.82);
      }
    } catch (err) {
      console.error("Settings load error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSaveThresholds = async () => {
    try {
      await updateSettings({
        pressure_drop_warn: pDropWarn,
        pressure_collapse_crit: pDropCrit,
        flow_surge_pct: flowSurge,
        night_flow_tolerance: nightFlow,
      });
      setMessage("AI & Sensor Thresholds updated successfully.");
      setTimeout(() => setMessage(null), 3000);
    } catch (err: any) {
      setMessage(`Save error: ${err.message}`);
    }
  };

  const handleSaveTariffs = async () => {
    try {
      await updateSettings({
        water_cost_per_kl: tariff,
        pumping_energy_kwh: pumpingEnergy,
        co2_factor: co2Factor,
      });
      setMessage("Economic tariff models updated successfully.");
      setTimeout(() => setMessage(null), 3000);
    } catch (err: any) {
      setMessage(`Save error: ${err.message}`);
    }
  };

  return (
    <DashboardShell
      title="Platform Settings & Calibrations"
      subtitle="Hydraulic Anomaly Envelopes, Municipal Water Tariffs & Edge Parameters"
    >
      {message && (
        <div className="p-3.5 rounded-xl bg-cyan-950/40 border border-cyan-500/50 text-cyan-300 text-xs font-semibold flex items-center gap-2">
          <CheckCircle className="w-4 h-4 text-[#00E5FF]" />
          <span>{message}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* AI & Sensor Thresholds */}
        <div className="aqua-card p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-[#162B55] pb-3">
            <Sliders className="w-5 h-5 text-[#00E5FF]" />
            <div>
              <h3 className="text-base font-bold text-white">
                AI Leakage Detection Thresholds
              </h3>
              <p className="text-xs text-[#80DEEA]">
                Adjust sensitivity of hybrid Isolation Forest and pressure alarms
              </p>
            </div>
          </div>

          <div className="space-y-4 text-xs">
            <div className="space-y-1">
              <div className="flex justify-between">
                <span className="text-slate-300 font-semibold">
                  Pressure Drop Warning Threshold
                </span>
                <b className="text-[#00E5FF]">{pDropWarn.toFixed(2)} Bar</b>
              </div>
              <input
                type="range"
                min={0.3}
                max={1.5}
                step={0.05}
                value={pDropWarn}
                onChange={(e) => setPDropWarn(parseFloat(e.target.value))}
                className="w-full accent-[#00E5FF] cursor-pointer"
              />
            </div>

            <div className="space-y-1">
              <div className="flex justify-between">
                <span className="text-slate-300 font-semibold">
                  Pressure Collapse Critical Threshold
                </span>
                <b className="text-red-400">{pDropCrit.toFixed(2)} Bar</b>
              </div>
              <input
                type="range"
                min={0.8}
                max={2.5}
                step={0.05}
                value={pDropCrit}
                onChange={(e) => setPDropCrit(parseFloat(e.target.value))}
                className="w-full accent-red-400 cursor-pointer"
              />
            </div>

            <div className="space-y-1">
              <div className="flex justify-between">
                <span className="text-slate-300 font-semibold">
                  Flow Surge Multiplier (%)
                </span>
                <b className="text-[#00FFC2]">{flowSurge}%</b>
              </div>
              <input
                type="range"
                min={110}
                max={250}
                step={5}
                value={flowSurge}
                onChange={(e) => setFlowSurge(parseInt(e.target.value))}
                className="w-full accent-[#00FFC2] cursor-pointer"
              />
            </div>

            <div className="space-y-1">
              <div className="flex justify-between">
                <span className="text-slate-300 font-semibold">
                  Minimum Night Flow (MNF) Tolerance
                </span>
                <b className="text-amber-400">{nightFlow.toFixed(1)} L/min</b>
              </div>
              <input
                type="range"
                min={5.0}
                max={50.0}
                step={1.0}
                value={nightFlow}
                onChange={(e) => setNightFlow(parseFloat(e.target.value))}
                className="w-full accent-amber-400 cursor-pointer"
              />
            </div>
          </div>

          <button
            onClick={handleSaveThresholds}
            className="w-full py-2.5 rounded-xl bg-[#00E5FF] hover:bg-[#00B4D8] text-black font-bold text-xs transition-all active:scale-95"
          >
            💾 Save Threshold Parameters
          </button>
        </div>

        {/* Economic Tariffs */}
        <div className="aqua-card p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-[#162B55] pb-3">
            <DollarSign className="w-5 h-5 text-[#00FFC2]" />
            <div>
              <h3 className="text-base font-bold text-white">
                Municipal Water Economics
              </h3>
              <p className="text-xs text-[#80DEEA]">
                Calibrate volumetric cost, pumping kWh & carbon emission factors
              </p>
            </div>
          </div>

          <div className="space-y-4 text-xs">
            <div className="space-y-1.5">
              <label className="text-slate-300 font-semibold">
                Municipal Water Cost per 1,000 Liters (kL) in INR
              </label>
              <input
                type="number"
                value={tariff}
                onChange={(e) => setTariff(parseFloat(e.target.value))}
                className="w-full px-3 py-2 rounded-lg bg-[#070D1E] border border-[#162B55] text-white text-xs"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-slate-300 font-semibold">
                Pumping Energy Consumption (kWh per kL)
              </label>
              <input
                type="number"
                step="0.05"
                value={pumpingEnergy}
                onChange={(e) => setPumpingEnergy(parseFloat(e.target.value))}
                className="w-full px-3 py-2 rounded-lg bg-[#070D1E] border border-[#162B55] text-white text-xs"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-slate-300 font-semibold">
                Carbon Emission Factor (kg CO₂ per kWh)
              </label>
              <input
                type="number"
                step="0.02"
                value={co2Factor}
                onChange={(e) => setCo2Factor(parseFloat(e.target.value))}
                className="w-full px-3 py-2 rounded-lg bg-[#070D1E] border border-[#162B55] text-white text-xs"
              />
            </div>
          </div>

          <button
            onClick={handleSaveTariffs}
            className="w-full py-2.5 rounded-xl bg-[#00FFC2] hover:bg-[#00E676] text-black font-bold text-xs transition-all active:scale-95"
          >
            💾 Save Economic Models
          </button>
        </div>
      </div>
    </DashboardShell>
  );
}
