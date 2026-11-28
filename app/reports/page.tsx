"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import { fetchReports } from "@/lib/api";
import { FileSpreadsheet, Download, FileText, CheckCircle2 } from "lucide-react";
import { formatNumber } from "@/lib/utils";

export default function ReportsPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [reportTitle, setReportTitle] = useState(
    "University Campus Water Audit & Leakage Assessment"
  );

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchReports();
      setData(res);
    } catch (err) {
      console.error("Reports fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const summary = data?.summary;
  const recent = data?.recent_incidents || [];

  return (
    <DashboardShell
      title="Executive Water Reports & Data Export"
      subtitle="Automated PDF Compliance Audits, Anomaly Logs & High-Frequency CSV Streams"
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* 2 Main Export Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* PDF Generator Card */}
        <div className="aqua-card p-6 flex flex-col justify-between space-y-4">
          <div className="space-y-3">
            <div className="p-3 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-[#00E5FF] w-fit">
              <FileText className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">
              Official Executive PDF Water Audit
            </h3>
            <p className="text-xs text-[#80DEEA] leading-relaxed">
              Generates a publication-grade PDF containing executive KPIs, zone audits, AI anomaly explanations, and conservation plans compiled with ReportLab.
            </p>

            <div className="space-y-1.5 pt-2">
              <label className="text-xs font-semibold text-slate-300">
                Custom Audit Report Title:
              </label>
              <input
                type="text"
                value={reportTitle}
                onChange={(e) => setReportTitle(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-[#070D1E] border border-[#162B55] text-white text-xs focus:outline-none focus:border-[#00E5FF]"
              />
            </div>

            <div className="p-3 rounded-lg bg-[#070D1E] border border-[#162B55] text-[11px] text-slate-300 space-y-1">
              <div className="font-bold text-[#80DEEA] uppercase text-[10px]">
                INCLUDED IN THIS REPORT:
              </div>
              <div>&bull; Executive KPI Scorecard & Campus Water Balance</div>
              <div>&bull; Zone-by-Zone Hydraulic Audit & Pressure Gradients</div>
              <div>&bull; AI Anomaly Engine Diagnostic Log & Root-Cause Breakdown</div>
              <div>&bull; Automated Motorized Valve ROI Quantification</div>
            </div>
          </div>

          <a
            href={`/api/reports/pdf?title=${encodeURIComponent(reportTitle)}`}
            download
            className="w-full py-3 rounded-xl bg-gradient-to-r from-[#00E5FF] to-[#00B4D8] hover:from-[#00E5FF] hover:to-[#2979FF] text-black font-bold text-xs flex items-center justify-center gap-2 shadow-[0_0_20px_rgba(0,229,255,0.35)] transition-all active:scale-95"
          >
            <Download className="w-4 h-4" />
            <span>📥 DOWNLOAD EXECUTIVE PDF AUDIT</span>
          </a>
        </div>

        {/* CSV Export Card */}
        <div className="aqua-card p-6 flex flex-col justify-between space-y-4">
          <div className="space-y-3">
            <div className="p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 w-fit">
              <FileSpreadsheet className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">
              Raw High-Frequency Telemetry Dataset (CSV)
            </h3>
            <p className="text-xs text-[#80DEEA] leading-relaxed">
              Export up to 1,000 intervals of real-time flow rate, pressure, and anomaly classification suitable for external ERP, GIS mapping, or SCADA ingestion.
            </p>

            <div className="p-3 rounded-lg bg-[#070D1E] border border-[#162B55] text-[11px] text-slate-300 space-y-1">
              <div className="font-bold text-[#00FFC2] uppercase text-[10px]">
                DATASET METADATA:
              </div>
              <div>&bull; Cumulative Inflow: {formatNumber(summary?.campus_water_balance_liters ?? 0, 0)} L</div>
              <div>&bull; Water Conserved by System: {formatNumber(summary?.total_water_saved_liters ?? 0, 0)} L</div>
              <div>&bull; Monitored Frequency: Sub-second Edge Ingestion</div>
              <div>&bull; Format: Standard Comma-Separated Values (.csv)</div>
            </div>
          </div>

          <a
            href="/api/reports/csv"
            download
            className="w-full py-3 rounded-xl bg-[#0D1B3E] hover:bg-[#162B55] border border-[#1A2E66] hover:border-[#00FFC2] text-[#00FFC2] font-bold text-xs flex items-center justify-center gap-2 transition-all active:scale-95"
          >
            <Download className="w-4 h-4" />
            <span>📥 EXPORT TELEMETRY HISTORY (CSV)</span>
          </a>
        </div>
      </div>

      {/* Recent Incident Audit Records Table */}
      <div className="aqua-card p-6">
        <h3 className="text-base font-bold text-white mb-3">
          Recent Logged Incident Audits
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#070D1E] text-[#80DEEA] uppercase tracking-wider text-[10px] border-b border-[#162B55]">
              <tr>
                <th className="py-2.5 px-3">ID</th>
                <th className="py-2.5 px-3">Timestamp</th>
                <th className="py-2.5 px-3">Zone</th>
                <th className="py-2.5 px-3">Incident Type</th>
                <th className="py-2.5 px-3">Severity</th>
                <th className="py-2.5 px-3">Anomaly Score</th>
                <th className="py-2.5 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#162B55]">
              {recent.map((i: any) => (
                <tr key={i.id} className="hover:bg-[#070D1E]/40">
                  <td className="py-2.5 px-3 font-mono text-[#00E5FF]">#{i.id}</td>
                  <td className="py-2.5 px-3 text-slate-300">{i.timestamp}</td>
                  <td className="py-2.5 px-3 font-semibold text-white">
                    {i.short_name || i.zone_id}
                  </td>
                  <td className="py-2.5 px-3 text-slate-300">{i.incident_type}</td>
                  <td className="py-2.5 px-3">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        i.severity === "CRITICAL"
                          ? "bg-red-500/20 text-red-400"
                          : "bg-yellow-500/20 text-yellow-400"
                      }`}
                    >
                      {i.severity}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 font-mono text-white">
                    {i.anomaly_score?.toFixed(2)}
                  </td>
                  <td className="py-2.5 px-3">
                    <span className="px-2 py-0.5 rounded text-[10px] bg-slate-800 text-slate-300 font-bold">
                      {i.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardShell>
  );
}
