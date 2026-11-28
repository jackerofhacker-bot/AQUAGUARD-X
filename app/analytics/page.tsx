"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import MetricCard from "@/components/MetricCard";
import { fetchAnalytics } from "@/lib/api";
import { formatNumber, formatCurrency } from "@/lib/utils";
import {
  TrendingUp,
  Flame,
  DollarSign,
  CloudRain,
  Leaf,
  ShieldCheck,
  Zap,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  Legend,
} from "recharts";

export default function AnalyticsDashboardPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchAnalytics();
      setData(res);
    } catch (err) {
      console.error("Analytics fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const loss = data?.loss_metrics;
  const kpis = data?.kpis;
  const daily = data?.daily_chart || [];
  const weekly = data?.weekly_chart || [];
  const monthly = data?.monthly_chart || [];
  const roi = data?.roi_benchmark;

  return (
    <DashboardShell
      title="Water Loss Calculator & Economic Analytics"
      subtitle="Quantifying Physical Wastage, Municipal Financial Losses & Carbon Footprint"
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* 4 Loss KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Active Leak Rate"
          value={formatNumber(loss?.active_loss_lpm ?? 0, 1)}
          unit="L/min"
          subtext="Current instantaneous loss rate"
          icon={Flame}
          status={(loss?.active_loss_lpm ?? 0) > 0 ? "critical" : "normal"}
        />
        <MetricCard
          title="Projected Daily Loss"
          value={formatNumber(loss?.daily_projected_loss_l ?? 0, 0)}
          unit="L/day"
          subtext={`~${formatNumber((loss?.daily_projected_loss_l ?? 0) / 1000, 1)} m³ every 24h`}
          icon={CloudRain}
          status={(loss?.active_loss_lpm ?? 0) > 0 ? "critical" : "normal"}
        />
        <MetricCard
          title="Financial Incurred Loss"
          value={formatCurrency(loss?.current_financial_loss_inr ?? 0)}
          unit="INR"
          subtext={`Daily: ${formatCurrency(loss?.daily_financial_loss_inr ?? 0)}`}
          icon={DollarSign}
          status={(loss?.active_loss_lpm ?? 0) > 0 ? "critical" : "normal"}
        />
        <MetricCard
          title="Carbon & Energy Impact"
          value={formatNumber(loss?.carbon_emissions_kg ?? 0, 1)}
          unit="kg CO₂"
          subtext={`${formatNumber(loss?.pumping_energy_wasted_kwh ?? 0, 1)} kWh Pumping Energy`}
          icon={Leaf}
          status="normal"
        />
      </div>

      {/* Automated Valve ROI Benchmark Banner */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-emerald-950/40 via-[#0D1B3E] to-cyan-950/40 border border-emerald-500/40 shadow-[0_0_30px_rgba(0,230,118,0.15)] flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-400 text-xs font-bold">
            <ShieldCheck className="w-4 h-4" />
            <span>AUTOMATED CUT-OFF ROI BENCHMARK</span>
          </div>
          <h3 className="text-xl font-extrabold text-white">
            1 Minute Automated Interception vs. 4.5 Hour Manual Response
          </h3>
          <p className="text-xs text-[#80DEEA] max-w-2xl">
            {roi?.roi_summary ||
              "Automated valve cutoff saves up to 99.6% of lost water compared to conventional university dispatch."}
          </p>
        </div>

        <div className="flex items-center gap-6 shrink-0 text-center">
          <div className="p-3 rounded-xl bg-[#070D1E] border border-[#162B55]">
            <div className="text-[10px] text-slate-400 uppercase">Saved Per Event</div>
            <div className="text-xl font-black text-emerald-400">
              {formatNumber(roi?.water_saved_per_incident_liters ?? 17500, 0)} L
            </div>
          </div>
          <div className="p-3 rounded-xl bg-[#070D1E] border border-[#162B55]">
            <div className="text-[10px] text-slate-400 uppercase">Cost Preserved</div>
            <div className="text-xl font-black text-[#00E5FF]">
              {formatCurrency(roi?.cost_saved_per_incident_inr ?? 1023)}
            </div>
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Daily Aggregated Campus Consumption (7 Days) */}
        <div className="aqua-card p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white tracking-wide">
              7-Day Daily Consumption Trend
            </h3>
            <p className="text-xs text-[#80DEEA]">
              Aggregated volumetric consumption across all 7 monitored campus sectors
            </p>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={daily} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#162B55" opacity={0.6} />
                <XAxis dataKey="day" stroke="#80DEEA" fontSize={10} tickLine={false} />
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
                <Bar dataKey="total_liters" name="Total Liters" fill="#00E5FF" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 12-Month Seasonal Water Budget & Tariffs */}
        <div className="aqua-card p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white tracking-wide">
              12-Month Seasonal Water Forecast (m³)
            </h3>
            <p className="text-xs text-[#80DEEA]">
              Extrapolated municipal bulk tariff billings (₹58.50 / kL)
            </p>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={monthly} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#162B55" opacity={0.6} />
                <XAxis dataKey="month" stroke="#80DEEA" fontSize={10} tickLine={false} />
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
                <Line
                  type="monotone"
                  dataKey="consumption_m3"
                  name="Consumption (m³)"
                  stroke="#00FFC2"
                  strokeWidth={2.5}
                  dot={{ r: 3, fill: "#00FFC2" }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </DashboardShell>
  );
}
