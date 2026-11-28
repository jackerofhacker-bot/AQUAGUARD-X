import { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface MetricCardProps {
  title: string;
  value: string | number;
  unit?: string;
  subtext?: string;
  icon?: LucideIcon | string;
  status?: "normal" | "warning" | "critical";
  trend?: string;
  className?: string;
}

export default function MetricCard({
  title,
  value,
  unit,
  subtext,
  icon: Icon,
  status = "normal",
  trend,
  className,
}: MetricCardProps) {
  const statusStyles = {
    normal: "border-[#1A2E66] hover:border-[#00E5FF]/60",
    warning: "border-yellow-500/60 bg-yellow-950/20 hover:border-yellow-500",
    critical: "border-red-500/70 bg-red-950/20 hover:border-red-500 shadow-[0_0_20px_rgba(255,23,68,0.2)]",
  };

  const accentColors = {
    normal: "bg-gradient-to-b from-[#00E5FF] to-[#00FFC2]",
    warning: "bg-gradient-to-b from-yellow-400 to-amber-600",
    critical: "bg-gradient-to-b from-red-500 to-rose-700",
  };

  return (
    <div
      className={cn(
        "aqua-card p-5 relative flex flex-col justify-between group",
        statusStyles[status],
        className
      )}
    >
      {/* Accent left indicator stripe */}
      <div
        className={cn(
          "absolute left-0 top-0 bottom-0 w-1",
          accentColors[status]
        )}
      />

      {/* Top Header */}
      <div className="flex items-start justify-between gap-2 mb-3">
        <span className="text-[11px] font-bold uppercase tracking-wider text-[#80DEEA]">
          {title}
        </span>
        {Icon && (
          <div className="p-2 rounded-lg bg-[#070D1E]/80 border border-[#162B55] text-[#00E5FF] group-hover:scale-110 transition-transform">
            {typeof Icon === "string" ? (
              <span className="text-base">{Icon}</span>
            ) : (
              <Icon className="w-4 h-4" />
            )}
          </div>
        )}
      </div>

      {/* Value */}
      <div className="flex items-baseline gap-1.5 my-1">
        <span className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          {value}
        </span>
        {unit && (
          <span className="text-xs font-semibold text-[#00E5FF]">{unit}</span>
        )}
      </div>

      {/* Subtext / Trend */}
      {(subtext || trend) && (
        <div className="mt-2 pt-2 border-t border-[#162B55]/70 flex items-center justify-between text-[11px]">
          <span className="text-slate-400 truncate">{subtext}</span>
          {trend && (
            <span
              className={cn(
                "font-bold shrink-0 ml-2",
                trend.startsWith("+")
                  ? "text-red-400"
                  : trend.startsWith("-")
                  ? "text-emerald-400"
                  : "text-[#00FFC2]"
              )}
            >
              {trend}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
