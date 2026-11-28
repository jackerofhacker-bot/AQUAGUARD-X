"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import MetricCard from "@/components/MetricCard";
import { fetchDashboard } from "@/lib/api";
import { KPISummary, Zone, AlertItem } from "@/lib/types";
import { formatNumber, formatCurrency } from "@/lib/utils";
import {
  Activity,
  AlertTriangle,
  Building2,
  CheckCircle2,
  Droplet,
  Flame,
  Gauge,
  TrendingDown,
  TrendingUp,
  Waves,
} from "lucide-react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  Legend,
} from "recharts";

export default function MainDashboardPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<{
    kpis: KPISummary;
    loss_metrics: any;
    zones: Zone[];
    recent_alerts: AlertItem[];
    hourly_chart: any[];
  } | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchDashboard();
      setData(res);
    } catch (err) {
      console.error("Dashboard fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 15000);
    return () => clearInterval(interval);
  }, []);

  const kpis = data?.kpis;
  const loss = data?.loss_metrics;
  const zones = data?.zones || [];
  const alerts = data?.recent_alerts || [];
  const hourly = data?.hourly_chart || [];

  return (
    <DashboardShell
      title="Central Campus Water Operations"
      subtitle="Real-Time IoT Ingestion Gateway"
      activeAlerts={kpis?.active_alerts || 0}
      systemHealth={kpis?.system_health_pct || 100}
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* 8 Core Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Total Water Consumption"
          value={formatNumber(kpis?.total_consumption_m3 ?? 0, 1)}
          unit="m³"
          subtext={`${formatNumber(kpis?.total_consumption_l ?? 0, 0)} Liters cumulative`}
          icon={Droplet}
          status="normal"
        />

        <MetricCard
          title="Current Water Flow Rate"
          value={formatNumber(kpis?.current_flow_rate_lpm ?? 0, 1)}
          unit="L/min"
          subtext="Nominal baseline ~510 L/min"
          icon={Waves}
          status={
            (kpis?.current_flow_rate_lpm ?? 0) > 600
              ? "critical"
              : (kpis?.current_flow_rate_lpm ?? 0) > 550
              ? "warning"
              : "normal"
          }
          trend={(kpis?.current_flow_rate_lpm ?? 0) > 550 ? "+Surge" : "Nominal"}
        />

        <MetricCard
          title="Total Leakage Incidents"
          value={kpis?.total_leakage_incidents ?? 0}
          unit="events"
          subtext={`${kpis?.active_alerts ?? 0} currently unresolved`}
          icon={AlertTriangle}
          status={(kpis?.active_alerts ?? 0) > 0 ? "critical" : "normal"}
        />

        <MetricCard
          title="Estimated Water Wastage"
          value={formatNumber(kpis?.total_water_wastage_l ?? 0, 0)}
          unit="Liters"
          subtext={`Loss Rate: ${kpis?.active_loss_lpm ?? 0} L/min (${formatCurrency(
            loss?.current_financial_loss_inr ?? 0
          )})`}
          icon={Flame}
          status={(kpis?.active_loss_lpm ?? 0) > 0 ? "critical" : "normal"}
        />

        <MetricCard
          title="Active Pipeline Zones"
          value={kpis?.active_pipeline_zones ?? "7/7"}
          unit="zones"
          subtext="100% telemetry coverage"
          icon={Building2}
          status="normal"
        />

        <MetricCard
          title="System Health Index"
          value={`${kpis?.system_health_pct ?? 100}%`}
          unit="health"
          subtext={`${kpis?.normal_zones_count ?? 7} optimal &bull; ${
            kpis?.critical_zones_count ?? 0
          } critical`}
          icon={Activity}
          status={
            (kpis?.system_health_pct ?? 100) < 80
              ? "critical"
              : (kpis?.system_health_pct ?? 100) < 95
              ? "warning"
              : "normal"
          }
        />

        <MetricCard
          title="Conserved by Valve Cutoff"
          value={formatNumber(kpis?.water_saved_l ?? 0, 0)}
          unit="Liters"
          subtext={`~${formatNumber(kpis?.water_saved_m3 ?? 0, 1)} m³ prevented loss`}
          icon={CheckCircle2}
          status="normal"
        />

        <MetricCard
          title="Sensor Ingestion Health"
          value={`${kpis?.sensor_online_pct ?? 100}%`}
          unit="online"
          subtext="16/16 Edge Nodes Connected"
          icon={Gauge}
          status="normal"
        />
      </div>

      {/* Main Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 24-Hour Campus Telemetry Area Chart */}
        <div className="lg:col-span-2 aqua-card p-6 flex flex-col justify-between">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-white tracking-wide">
                24-Hour Campus Inflow Trajectory
              </h3>
              <p className="text-xs text-[#80DEEA]">
                Aggregated flow rate (L/min) across all 7 monitored distribution trunks
              </p>
            </div>
            <span className="px-2.5 py-1 rounded-md text-[10px] font-bold bg-[#00E5FF]/10 text-[#00E5FF] border border-[#00E5FF]/30">
              Live Feed
            </span>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={hourly} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="flowGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00E5FF" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#00E5FF" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#162B55" opacity={0.6} />
                <XAxis dataKey="time" stroke="#80DEEA" fontSize={10} tickLine={false} />
                <YAxis stroke="#80DEEA" fontSize={10} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0D1B3E",
                    borderColor: "#1A2E66",
                    borderRadius: "8px",
                    color: "#FFFFFF",
                    fontSize: "12px",
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="total_flow"
                  name="Total Campus Flow (L/min)"
                  stroke="#00E5FF"
                  strokeWidth={2.5}
                  fillOpacity={1}
                  fill="url(#flowGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Zone Hydraulic Balance Quick Overview */}
        <div className="aqua-card p-6 flex flex-col justify-between">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white tracking-wide">
              Zone Status Overview
            </h3>
            <p className="text-xs text-[#80DEEA]">
              Current flow capacity vs. baseline nominal
            </p>
          </div>

          <div className="space-y-3 overflow-y-auto max-h-72 pr-1">
            {zones.map((z) => {
              const isCrit = z.status === "CRITICAL";
              const isWarn = z.status === "WARNING";
              return (
                <div
                  key={z.zone_id}
                  className={`p-3 rounded-xl border flex items-center justify-between text-xs transition-all ${
                    isCrit
                      ? "border-red-500/60 bg-red-950/20"
                      : isWarn
                      ? "border-yellow-500/60 bg-yellow-950/20"
                      : "border-[#162B55] bg-[#070D1E]/60"
                  }`}
                >
                  <div>
                    <div className="font-bold text-white">{z.short_name}</div>
                    <div className="text-[10px] text-slate-400">
                      {z.current_flow_lpm.toFixed(1)} L/m &bull; {z.current_pressure_bar.toFixed(2)} Bar
                    </div>
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      isCrit
                        ? "bg-red-500 text-white animate-pulse"
                        : isWarn
                        ? "bg-yellow-400 text-black"
                        : "bg-emerald-500/20 text-emerald-300"
                    }`}
                  >
                    {z.status}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Campus Zone Detailed Grid Table */}
      <div className="aqua-card p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-white tracking-wide">
              Campus Hydraulic Distribution Network
            </h3>
            <p className="text-xs text-[#80DEEA]">
              Active sector telemetry, motorized isolation actuators, and flow differentials
            </p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#070D1E] text-[#80DEEA] uppercase tracking-wider text-[10px] border-b border-[#162B55]">
              <tr>
                <th className="py-3 px-4">Zone ID</th>
                <th className="py-3 px-4">Facility Name</th>
                <th className="py-3 px-4">Sector</th>
                <th className="py-3 px-4">Current Flow</th>
                <th className="py-3 px-4">Nominal Flow</th>
                <th className="py-3 px-4">Pressure</th>
                <th className="py-3 px-4">Isolation Valve</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#162B55]">
              {zones.map((z) => {
                const isCrit = z.status === "CRITICAL";
                const isWarn = z.status === "WARNING";
                return (
                  <tr
                    key={z.zone_id}
                    className="hover:bg-[#070D1E]/50 transition-colors"
                  >
                    <td className="py-3 px-4 font-mono font-bold text-[#00E5FF]">
                      {z.zone_id}
                    </td>
                    <td className="py-3 px-4 font-semibold text-white">{z.name}</td>
                    <td className="py-3 px-4 text-slate-300">{z.category}</td>
                    <td className="py-3 px-4 font-bold text-white">
                      {z.current_flow_lpm.toFixed(1)} L/min
                    </td>
                    <td className="py-3 px-4 text-slate-400">
                      {z.base_flow_lpm.toFixed(1)} L/min
                    </td>
                    <td className="py-3 px-4 font-mono text-[#00FFC2]">
                      {z.current_pressure_bar.toFixed(2)} Bar
                    </td>
                    <td className="py-3 px-4">
                      <span className="px-2 py-0.5 rounded bg-[#162B55] text-slate-200 font-mono text-[10px]">
                        {z.valve_status || "OPEN"} ({z.valve_position ?? 100}%)
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span
                        className={`px-2.5 py-0.5 rounded text-[10px] font-bold ${
                          isCrit
                            ? "bg-red-500/20 text-red-400 border border-red-500/40"
                            : isWarn
                            ? "bg-yellow-500/20 text-yellow-400 border border-yellow-500/40"
                            : "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40"
                        }`}
                      >
                        ● {z.status}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardShell>
  );
}
