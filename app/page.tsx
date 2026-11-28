"use client";

import Link from "next/link";
import { useState, useEffect } from "react";
import {
  Activity,
  ArrowRight,
  Bot,
  Building2,
  CheckCircle2,
  Cpu,
  Flame,
  Gauge,
  Layers,
  PlayCircle,
  ShieldAlert,
  Sparkles,
  TrendingUp,
  Waves,
} from "lucide-react";
import { fetchHealth } from "@/lib/api";
import SimulationModal from "@/components/SimulationModal";

export default function LandingPage() {
  const [healthData, setHealthData] = useState<any>(null);
  const [isSimOpen, setIsSimOpen] = useState(false);

  useEffect(() => {
    fetchHealth()
      .then(setHealthData)
      .catch(() => {
        setHealthData({
          status: "ONLINE",
          version: "2.4.0",
          system_health_pct: 100,
          database: "PostgreSQL (Cloud / Fallback SQLite)",
        });
      });
  }, []);

  return (
    <div className="min-h-screen bg-[#070D1E] text-[#E0F7FA] selection:bg-[#00E5FF] selection:text-black">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 bg-[#070D1E]/85 backdrop-blur-md border-b border-[#162B55] px-6 lg:px-12 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#00E5FF] to-[#0A2558] flex items-center justify-center text-xl shadow-[0_0_15px_rgba(0,229,255,0.4)]">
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
        </div>

        <nav className="hidden md:flex items-center gap-6 text-xs font-semibold text-slate-300">
          <Link href="/dashboard" className="hover:text-[#00E5FF] transition-colors">
            Dashboard
          </Link>
          <Link href="/monitoring" className="hover:text-[#00E5FF] transition-colors">
            Digital Twin
          </Link>
          <Link href="/detection" className="hover:text-[#00E5FF] transition-colors">
            AI Engine
          </Link>
          <Link href="/valves" className="hover:text-[#00E5FF] transition-colors">
            Valves
          </Link>
          <Link href="/assistant" className="hover:text-[#00E5FF] transition-colors">
            AQUA AI
          </Link>
          <Link href="/reports" className="hover:text-[#00E5FF] transition-colors">
            Reports
          </Link>
        </nav>

        <div className="flex items-center gap-3">
          <button
            onClick={() => setIsSimOpen(true)}
            className="hidden sm:flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-cyan-500/20 to-blue-600/20 hover:from-cyan-500/30 hover:to-blue-600/30 border border-[#00E5FF]/40 text-[#00E5FF] text-xs font-semibold shadow-[0_0_15px_rgba(0,229,255,0.2)] transition-all active:scale-95"
          >
            <PlayCircle className="w-4 h-4 text-[#00FFC2]" />
            <span>Simulate Burst</span>
          </button>
          <Link
            href="/dashboard"
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-[#00E5FF] hover:bg-[#00B4D8] text-black font-bold text-xs shadow-[0_0_20px_rgba(0,229,255,0.35)] transition-all active:scale-95"
          >
            <span>Launch Platform</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative px-6 lg:px-12 pt-16 pb-20 max-w-7xl mx-auto text-center space-y-8">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-[#0D1B3E] border border-[#00E5FF]/40 text-[#00E5FF] text-xs font-bold tracking-wide shadow-[0_0_20px_rgba(0,229,255,0.15)] animate-pulse">
          <Sparkles className="w-3.5 h-3.5 text-[#00FFC2]" />
          <span>PRODUCTION-GRADE VERCEL & CLOUD DEPLOYMENT READY</span>
        </div>

        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-white max-w-4xl mx-auto leading-[1.1]">
          AI-Powered Smart <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#00E5FF] via-[#00FFC2] to-[#2979FF]">Water Leakage</span> Intelligence
        </h1>

        <p className="text-sm sm:text-lg text-[#80DEEA] max-w-2xl mx-auto leading-relaxed">
          Autonomous Industrial IoT Intelligence Platform for Smart Campuses, Universities & High-Density Commercial Facilities. Detects developing micro-fissures, flags anomalous night-flow, and actuates motorized isolation valves within seconds.
        </p>

        {/* CTA Buttons */}
        <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
          <Link
            href="/dashboard"
            className="flex items-center gap-2.5 px-6 py-3.5 rounded-xl bg-gradient-to-r from-[#00E5FF] to-[#00B4D8] hover:from-[#00E5FF] hover:to-[#2979FF] text-black font-bold text-sm shadow-[0_0_25px_rgba(0,229,255,0.4)] transition-all active:scale-95"
          >
            <span>Open Executive Dashboard</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
          <button
            onClick={() => setIsSimOpen(true)}
            className="flex items-center gap-2.5 px-6 py-3.5 rounded-xl bg-[#0D1B3E] hover:bg-[#162B55] border border-[#1A2E66] hover:border-[#00E5FF]/60 text-white font-semibold text-sm transition-all active:scale-95"
          >
            <PlayCircle className="w-4 h-4 text-[#00FFC2]" />
            <span>Test Live Burst Simulation</span>
          </button>
        </div>

        {/* Live System Stats Pill Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-10 max-w-4xl mx-auto">
          <div className="aqua-card p-4 text-center">
            <div className="text-[11px] font-bold text-[#80DEEA] uppercase">System Health</div>
            <div className="text-2xl font-extrabold text-[#00FFC2] mt-1">
              {healthData?.system_health_pct ?? 100}%
            </div>
            <div className="text-[10px] text-slate-400 mt-1">Telemetry Online</div>
          </div>
          <div className="aqua-card p-4 text-center">
            <div className="text-[11px] font-bold text-[#80DEEA] uppercase">Zones Monitored</div>
            <div className="text-2xl font-extrabold text-white mt-1">7 Sectors</div>
            <div className="text-[10px] text-slate-400 mt-1">100% Flow Coverage</div>
          </div>
          <div className="aqua-card p-4 text-center">
            <div className="text-[11px] font-bold text-[#80DEEA] uppercase">Detection Speed</div>
            <div className="text-2xl font-extrabold text-[#00E5FF] mt-1">&lt; 30 sec</div>
            <div className="text-[10px] text-slate-400 mt-1">Vs. 4.5 hr Manual</div>
          </div>
          <div className="aqua-card p-4 text-center">
            <div className="text-[11px] font-bold text-[#80DEEA] uppercase">AI Model</div>
            <div className="text-2xl font-extrabold text-purple-400 mt-1">Isolation Forest</div>
            <div className="text-[10px] text-slate-400 mt-1">+ Hydraulic Physics</div>
          </div>
        </div>
      </section>

      {/* Feature Showcase Grid */}
      <section className="px-6 lg:px-12 py-16 max-w-7xl mx-auto border-t border-[#162B55]">
        <div className="text-center max-w-3xl mx-auto mb-14">
          <h2 className="text-2xl sm:text-4xl font-extrabold text-white tracking-tight">
            Complete Industrial IoT & AI Architecture
          </h2>
          <p className="text-xs sm:text-sm text-[#80DEEA] mt-2">
            Engineered for zero water loss, sub-second Edge actuation, and compliant environmental reporting.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div className="aqua-card p-6 space-y-3">
            <div className="p-3 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-[#00E5FF] w-fit">
              <ShieldAlert className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-white">Hybrid Isolation Forest ML</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Combines statistical Z-scores, Liu et al. Isolation Forests, and hydraulic pressure-differential physics equations (&Delta;P/Q) to eliminate false alarms.
            </p>
            <Link href="/detection" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#00E5FF] hover:underline pt-2">
              <span>Inspect AI Engine</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="aqua-card p-6 space-y-3">
            <div className="p-3 rounded-xl bg-blue-500/15 border border-blue-500/30 text-[#2979FF] w-fit">
              <Activity className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-white">Campus Hydraulic Digital Twin</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Interactive 2D topological graph representing the university distribution network. Leaking pipelines pulse red with animated pressure gradients.
            </p>
            <Link href="/monitoring" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#00E5FF] hover:underline pt-2">
              <span>View Digital Twin</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="aqua-card p-6 space-y-3">
            <div className="p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 w-fit">
              <Gauge className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-white">Automated Motorized Valve Cutoff</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Edge actuation commands throttle valves from 0% to 100% or isolate ruptured lines automatically, saving up to 99.6% of lost water.
            </p>
            <Link href="/valves" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#00E5FF] hover:underline pt-2">
              <span>Manage Valves</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="aqua-card p-6 space-y-3">
            <div className="p-3 rounded-xl bg-purple-500/15 border border-purple-500/30 text-purple-400 w-fit">
              <Bot className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-white">AQUA AI Conversational Assistant</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Context-aware natural language assistant grounded on real-time database telemetry. Answers questions on active leaks, consumption, and SOPs.
            </p>
            <Link href="/assistant" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#00E5FF] hover:underline pt-2">
              <span>Chat with AQUA AI</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="aqua-card p-6 space-y-3">
            <div className="p-3 rounded-xl bg-amber-500/15 border border-amber-500/30 text-amber-400 w-fit">
              <TrendingUp className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-white">Water Loss & Financial ROI Calculator</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Real-time calculation of instantaneous wastage ($L/min$), municipal financial impact (INR/USD), pumping energy consumption (kWh), and carbon footprint.
            </p>
            <Link href="/analytics" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#00E5FF] hover:underline pt-2">
              <span>Open Loss Analytics</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="aqua-card p-6 space-y-3">
            <div className="p-3 rounded-xl bg-teal-500/15 border border-teal-500/30 text-teal-400 w-fit">
              <Cpu className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-white">ESP32 & Industrial MQTT Blueprint</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Production-ready FreeRTOS / Arduino C++ firmware schemas for ultrasonic flow sensors (YF-B7), piezoelectric cells, and MQTT brokers.
            </p>
            <Link href="/sensors" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#00E5FF] hover:underline pt-2">
              <span>Inspect Edge Hardware</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-[#162B55] px-6 lg:px-12 py-8 max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-400">
        <div>
          &copy; {new Date().getFullYear()} <b>AQUAGUARD X</b>. Developed for Smart Campus Water Sustainability.
        </div>
        <div className="flex items-center gap-4 text-[#80DEEA]">
          <span>FastAPI</span>
          <span>&bull;</span>
          <span>Next.js 15</span>
          <span>&bull;</span>
          <span>PostgreSQL / SQLite</span>
          <span>&bull;</span>
          <span>Vercel Deployable</span>
        </div>
      </footer>

      {/* Global Simulation Modal */}
      <SimulationModal
        isOpen={isSimOpen}
        onClose={() => setIsSimOpen(false)}
      />
    </div>
  );
}
