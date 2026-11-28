"use client";

import { useEffect, useState } from "react";
import { Activity, PlayCircle, RefreshCw, ShieldAlert, Sparkles } from "lucide-react";

interface HeaderProps {
  title: string;
  subtitle?: string;
  activeAlerts?: number;
  onOpenSimulation?: () => void;
  onRefresh?: () => void;
  isRefreshing?: boolean;
}

export default function Header({
  title,
  subtitle,
  activeAlerts = 0,
  onOpenSimulation,
  onRefresh,
  isRefreshing = false,
}: HeaderProps) {
  const [timeStr, setTimeStr] = useState<string>("");

  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      setTimeStr(now.toTimeString().split(" ")[0]);
    };
    updateTime();
    const interval = setInterval(updateTime, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="sticky top-0 z-20 bg-[#070D1E]/80 backdrop-blur-md border-b border-[#162B55] px-6 py-4 flex flex-wrap items-center justify-between gap-4">
      {/* Title & Organization */}
      <div>
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold tracking-tight text-[#00E5FF] leading-tight">
            {title}
          </h1>
          {activeAlerts > 0 ? (
            <span className="flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-red-500/20 border border-red-500 text-red-400 pulse-critical">
              <span className="w-2 h-2 rounded-full bg-red-500 animate-ping" />
              🔴 CRITICAL LEAK ACTIVE ({activeAlerts})
            </span>
          ) : (
            <span className="flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/15 border border-emerald-500/40 text-emerald-400">
              <span className="w-2 h-2 rounded-full bg-emerald-400" />
              🟢 ALL SYSTEMS OPTIMAL
            </span>
          )}
        </div>
        {subtitle && (
          <p className="text-xs text-[#80DEEA] mt-1 font-medium flex items-center gap-2">
            <span>Apex Metropolitan Smart Campus</span>
            <span>&bull;</span>
            <span>{subtitle}</span>
          </p>
        )}
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-3">
        {/* Live Simulation Button */}
        {onOpenSimulation && (
          <button
            onClick={onOpenSimulation}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-cyan-500/20 to-blue-600/20 hover:from-cyan-500/30 hover:to-blue-600/30 border border-[#00E5FF]/40 text-[#00E5FF] text-xs font-semibold shadow-[0_0_12px_rgba(0,229,255,0.2)] transition-all active:scale-95"
          >
            <PlayCircle className="w-4 h-4 text-[#00FFC2]" />
            <span>Simulate Scenario</span>
          </button>
        )}

        {/* Manual Refresh Button */}
        {onRefresh && (
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className="p-2 rounded-lg bg-[#0D1B3E] hover:bg-[#162B55] border border-[#1A2E66] text-slate-300 hover:text-white transition-all disabled:opacity-50"
            title="Refresh Data"
          >
            <RefreshCw className={`w-4 h-4 ${isRefreshing ? "animate-spin text-[#00E5FF]" : ""}`} />
          </button>
        )}

        {/* Digital Time Pill */}
        <div className="hidden sm:flex flex-col items-end px-3 py-1 rounded-lg bg-[#0D1B3E] border border-[#162B55]">
          <span className="text-[10px] font-semibold text-[#80DEEA] tracking-wider uppercase">
            Live Telemetry
          </span>
          <span className="text-xs font-bold text-[#00FFC2] font-mono">
            {timeStr || "--:--:--"}
          </span>
        </div>
      </div>
    </header>
  );
}
