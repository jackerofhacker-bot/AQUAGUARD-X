"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import { fetchAlerts, resolveAlert } from "@/lib/api";
import { AlertItem } from "@/lib/types";
import { formatCurrency, getSeverityColor } from "@/lib/utils";
import { Bell, CheckCircle2, Flame, AlertTriangle, ShieldCheck, Filter } from "lucide-react";

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [counts, setCounts] = useState<{
    critical: number;
    warning: number;
    resolved: number;
    total: number;
  }>({ critical: 0, warning: 0, resolved: 0, total: 0 });
  const [loading, setLoading] = useState(true);
  const [filterSeverity, setFilterSeverity] = useState<string>("ALL");
  const [filterStatus, setFilterStatus] = useState<string>("ACTIVE");
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchAlerts(
        filterStatus === "ALL" ? undefined : filterStatus,
        filterSeverity === "ALL" ? undefined : filterSeverity
      );
      setAlerts(res.alerts);
      setCounts(res.counts);
    } catch (err) {
      console.error("Alerts fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [filterSeverity, filterStatus]);

  const handleResolve = async (id: number) => {
    try {
      await resolveAlert(id);
      setActionMsg(`Incident #${id} marked as resolved.`);
      loadData();
      setTimeout(() => setActionMsg(null), 3000);
    } catch (err: any) {
      setActionMsg(`Failed to resolve: ${err.message}`);
    }
  };

  return (
    <DashboardShell
      title="Smart Alert & Incident Centre"
      subtitle="Color-Coded Priority Notifications & Automated Work-Order Generation"
      activeAlerts={counts.critical}
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* 4 Severity Banner Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-red-500/60 bg-red-950/20 text-center space-y-1">
          <div className="text-[10px] font-bold text-red-400 uppercase tracking-wider">
            Critical (Red)
          </div>
          <div className="text-3xl font-black text-red-400">{counts.critical}</div>
          <div className="text-[10px] text-slate-400">Active Rupture Alerts</div>
        </div>

        <div className="p-4 rounded-xl border border-yellow-500/60 bg-yellow-950/20 text-center space-y-1">
          <div className="text-[10px] font-bold text-yellow-400 uppercase tracking-wider">
            Warning (Yellow)
          </div>
          <div className="text-3xl font-black text-yellow-400">{counts.warning}</div>
          <div className="text-[10px] text-slate-400">Suspected Pressure Drops</div>
        </div>

        <div className="p-4 rounded-xl border border-emerald-500/60 bg-emerald-950/20 text-center space-y-1">
          <div className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider">
            Resolved (Green)
          </div>
          <div className="text-3xl font-black text-emerald-400">{counts.resolved}</div>
          <div className="text-[10px] text-slate-400">Stabilized / Neutralized</div>
        </div>

        <div className="p-4 rounded-xl border border-slate-700 bg-slate-900/40 text-center space-y-1">
          <div className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
            Offline (Grey)
          </div>
          <div className="text-3xl font-black text-slate-400">0</div>
          <div className="text-[10px] text-slate-500">Sensor Disconnections</div>
        </div>
      </div>

      {actionMsg && (
        <div className="p-3 rounded-lg bg-emerald-950/40 border border-emerald-500/40 text-emerald-300 text-xs font-semibold">
          {actionMsg}
        </div>
      )}

      {/* Filter Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#162B55] pb-4 text-xs">
        <div className="flex items-center gap-3">
          <Filter className="w-4 h-4 text-[#00E5FF]" />
          <span className="font-semibold text-slate-300">Severity:</span>
          {["ALL", "CRITICAL", "WARNING", "NORMAL"].map((s) => (
            <button
              key={s}
              onClick={() => setFilterSeverity(s)}
              className={`px-3 py-1 rounded-lg font-semibold transition-all ${
                filterSeverity === s
                  ? "bg-[#00E5FF] text-black font-bold"
                  : "bg-[#0D1B3E] text-slate-300 hover:text-white"
              }`}
            >
              {s}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="font-semibold text-slate-300">Status:</span>
          {["ACTIVE", "ALL", "RESOLVED"].map((st) => (
            <button
              key={st}
              onClick={() => setFilterStatus(st)}
              className={`px-3 py-1 rounded-lg font-semibold transition-all ${
                filterStatus === st
                  ? "bg-[#00FFC2] text-black font-bold"
                  : "bg-[#0D1B3E] text-slate-300 hover:text-white"
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {/* Incident List */}
      <div className="space-y-4">
        {alerts.length === 0 ? (
          <div className="aqua-card p-12 text-center text-slate-400 text-sm">
            No alert notifications match the selected criteria.
          </div>
        ) : (
          alerts.map((inc) => {
            const isCrit = inc.severity === "CRITICAL";
            const isWarn = inc.severity === "WARNING";
            const isResolved = inc.status === "RESOLVED";

            return (
              <div
                key={inc.id}
                className={`aqua-card p-5 border-l-4 transition-all ${
                  isCrit
                    ? "border-l-red-500 border-red-500/40"
                    : isWarn
                    ? "border-l-yellow-400 border-yellow-500/40"
                    : "border-l-emerald-400 border-emerald-500/40"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#162B55] pb-2.5 mb-3">
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-white text-sm">
                      Incident #{inc.id} &bull; {inc.short_name || inc.zone_id}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        isCrit
                          ? "bg-red-500 text-white"
                          : isWarn
                          ? "bg-yellow-400 text-black"
                          : "bg-emerald-500/20 text-emerald-400"
                      }`}
                    >
                      {inc.severity}
                    </span>
                  </div>

                  <div className="flex items-center gap-3 text-xs">
                    <span className="text-[#80DEEA]">{inc.timestamp}</span>
                    <span
                      className={`px-2.5 py-0.5 rounded text-[10px] font-bold ${
                        isResolved
                          ? "bg-emerald-950 text-emerald-400 border border-emerald-600"
                          : "bg-red-950 text-red-400 border border-red-600 animate-pulse"
                      }`}
                    >
                      {inc.status}
                    </span>
                  </div>
                </div>

                <div className="space-y-2 text-xs">
                  <div>
                    <span className="text-slate-400 font-semibold">AI Diagnosis: </span>
                    <span className="text-white">{inc.explanation}</span>
                  </div>
                  <div>
                    <span className="text-[#00FFC2] font-semibold">Recommended SOP: </span>
                    <span className="text-slate-200">{inc.recommendation}</span>
                  </div>
                </div>

                <div className="mt-3 pt-3 border-t border-[#162B55] flex flex-wrap items-center justify-between gap-4 text-xs">
                  <div className="flex items-center gap-4 text-slate-400">
                    <span>
                      Anomaly Score: <b className="text-white">{inc.anomaly_score.toFixed(2)}</b>
                    </span>
                    <span>
                      Loss Rate:{" "}
                      <b className="text-[#00E5FF]">{inc.flow_loss_rate_lpm} L/min</b>
                    </span>
                    <span>
                      Water Lost:{" "}
                      <b className="text-white">{inc.total_water_lost_l.toFixed(1)} L</b>
                    </span>
                    <span>
                      Financial Cost:{" "}
                      <b className="text-white">{formatCurrency(inc.estimated_financial_loss)}</b>
                    </span>
                  </div>

                  {!isResolved && (
                    <button
                      onClick={() => handleResolve(inc.id)}
                      className="px-3.5 py-1.5 rounded-lg bg-emerald-500 hover:bg-emerald-600 text-black font-bold text-xs transition-all active:scale-95"
                    >
                      Resolve Incident #{inc.id}
                    </button>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </DashboardShell>
  );
}
