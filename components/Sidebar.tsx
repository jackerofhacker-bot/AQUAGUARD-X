"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Activity,
  ShieldAlert,
  Cpu,
  Building2,
  TrendingUp,
  Bell,
  Bot,
  FileSpreadsheet,
  Gauge,
  Sliders,
  PlayCircle,
  Home,
  CheckCircle2,
} from "lucide-react";

interface SidebarProps {
  onOpenSimulation?: () => void;
  systemHealth?: number;
}

const NAV_ITEMS = [
  { name: "Landing Overview", href: "/", icon: Home },
  { name: "Executive Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Live Monitoring", href: "/monitoring", icon: Activity },
  { name: "AI Leakage Detection", href: "/detection", icon: ShieldAlert },
  { name: "Sensor Inventory", href: "/sensors", icon: Cpu },
  { name: "Building Zones", href: "/zones", icon: Building2 },
  { name: "Water Analytics", href: "/analytics", icon: TrendingUp },
  { name: "Alerts & Notifications", href: "/alerts", icon: Bell },
  { name: "AQUA AI Assistant", href: "/assistant", icon: Bot },
  { name: "Reports & Audits", href: "/reports", icon: FileSpreadsheet },
  { name: "Motorized Valves", href: "/valves", icon: Gauge },
  { name: "Platform Settings", href: "/settings", icon: Sliders },
];

export default function Sidebar({ onOpenSimulation, systemHealth = 100 }: SidebarProps) {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-[#0A142D] border-r border-[#162B55] flex flex-col h-screen sticky top-0 shrink-0 select-none z-30">
      {/* Brand Header */}
      <div className="p-5 border-b border-[#162B55]">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#00E5FF] to-[#0A2558] flex items-center justify-center text-xl shadow-[0_0_15px_rgba(0,229,255,0.4)] group-hover:scale-105 transition-transform">
            💧
          </div>
          <div>
            <div className="text-lg font-extrabold tracking-wider text-[#00E5FF] leading-tight">
              AQUAGUARD X
            </div>
            <div className="text-[10px] font-semibold tracking-widest text-[#80DEEA] uppercase">
              AI Water Intelligence
            </div>
          </div>
        </Link>

        {/* Live Status Pill */}
        <div className="mt-3.5 flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-[#070D1E]/80 border border-[#1A2E66]">
          <div className="flex items-center gap-2">
            <span
              className={`w-2 h-2 rounded-full ${
                systemHealth < 80 ? "bg-red-500 animate-ping" : "bg-emerald-400"
              }`}
            />
            <span className="text-[11px] font-medium text-slate-300">
              {systemHealth < 80 ? "Hydraulic Alert" : "System Optimal"}
            </span>
          </div>
          <span className="text-[11px] font-bold text-[#00FFC2]">{systemHealth}%</span>
        </div>
      </div>

      {/* Simulation Trigger Banner */}
      <div className="px-3 pt-3">
        <button
          onClick={onOpenSimulation}
          className="w-full py-2.5 px-3 rounded-xl bg-gradient-to-r from-cyan-500/20 to-blue-600/20 hover:from-cyan-500/30 hover:to-blue-600/30 border border-[#00E5FF]/40 text-[#00E5FF] font-semibold text-xs flex items-center justify-center gap-2 transition-all shadow-[0_0_15px_rgba(0,229,255,0.15)] hover:shadow-[0_0_20px_rgba(0,229,255,0.3)] active:scale-95"
        >
          <PlayCircle className="w-4 h-4 animate-pulse text-[#00FFC2]" />
          <span>⚡ LIVE SIMULATION</span>
        </button>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
        <div className="text-[10px] font-bold tracking-wider text-[#546E7A] uppercase px-3 py-1">
          Navigation
        </div>
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                isActive
                  ? "bg-[#00E5FF]/15 text-[#00E5FF] border border-[#00E5FF]/30 font-semibold shadow-[0_0_10px_rgba(0,229,255,0.15)]"
                  : "text-slate-300 hover:text-white hover:bg-[#0D1B3E] border border-transparent"
              }`}
            >
              <Icon
                className={`w-4 h-4 shrink-0 ${
                  isActive ? "text-[#00E5FF]" : "text-slate-400"
                }`}
              />
              <span className="truncate">{item.name}</span>
            </Link>
          );
        })}
      </nav>

      {/* Operator Footer */}
      <div className="p-3.5 border-t border-[#162B55] bg-[#070D1E]/60 text-[11px]">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-[#80DEEA] text-[10px]">OPERATOR</div>
            <div className="text-white font-semibold">Chief Facility Eng.</div>
          </div>
          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-[#00FFC2]/15 text-[#00FFC2] border border-[#00FFC2]/30">
            ADMIN
          </span>
        </div>
        <div className="mt-2 text-[10px] text-[#546E7A] flex items-center justify-between">
          <span>AquaGuard X v2.4.0</span>
          <span className="text-emerald-400 flex items-center gap-1">
            <CheckCircle2 className="w-2.5 h-2.5" /> Vercel Ready
          </span>
        </div>
      </div>
    </aside>
  );
}
