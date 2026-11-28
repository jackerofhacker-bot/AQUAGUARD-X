"use client";

import { useState } from "react";
import Sidebar from "./Sidebar";
import Header from "./Header";
import SimulationModal from "./SimulationModal";

interface DashboardShellProps {
  children: React.ReactNode;
  title: string;
  subtitle?: string;
  activeAlerts?: number;
  systemHealth?: number;
  onRefresh?: () => void;
  isRefreshing?: boolean;
}

export default function DashboardShell({
  children,
  title,
  subtitle,
  activeAlerts = 0,
  systemHealth = 100,
  onRefresh,
  isRefreshing,
}: DashboardShellProps) {
  const [isSimOpen, setIsSimOpen] = useState(false);

  return (
    <div className="flex min-h-screen bg-[#070D1E] text-[#E0F7FA]">
      {/* Sidebar */}
      <Sidebar
        onOpenSimulation={() => setIsSimOpen(true)}
        systemHealth={systemHealth}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <Header
          title={title}
          subtitle={subtitle}
          activeAlerts={activeAlerts}
          onOpenSimulation={() => setIsSimOpen(true)}
          onRefresh={onRefresh}
          isRefreshing={isRefreshing}
        />
        <main className="flex-1 p-6 md:p-8 max-w-7xl w-full mx-auto space-y-6">
          {children}
        </main>
      </div>

      {/* Global Simulation Modal */}
      <SimulationModal
        isOpen={isSimOpen}
        onClose={() => setIsSimOpen(false)}
        onCompleted={onRefresh}
      />
    </div>
  );
}
