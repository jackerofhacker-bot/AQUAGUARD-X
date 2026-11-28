import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatNumber(num: number, decimals: number = 1): string {
  if (num === undefined || num === null || isNaN(num)) return "0";
  return num.toLocaleString("en-US", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

export function formatCurrency(num: number, currency: string = "₹"): string {
  if (num === undefined || num === null || isNaN(num)) return `${currency}0.00`;
  return `${currency}${num.toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

export function getSeverityColor(severity: string) {
  switch (severity?.toUpperCase()) {
    case "CRITICAL":
      return {
        bg: "bg-red-500/15",
        border: "border-red-500",
        text: "text-red-400",
        badge: "bg-red-500/20 text-red-300 border-red-500/40",
        glow: "shadow-[0_0_15px_rgba(255,23,68,0.35)]",
      };
    case "WARNING":
      return {
        bg: "bg-yellow-500/15",
        border: "border-yellow-500",
        text: "text-yellow-400",
        badge: "bg-yellow-500/20 text-yellow-300 border-yellow-500/40",
        glow: "shadow-[0_0_15px_rgba(255,214,0,0.3)]",
      };
    default:
      return {
        bg: "bg-emerald-500/15",
        border: "border-emerald-500",
        text: "text-emerald-400",
        badge: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
        glow: "shadow-[0_0_15px_rgba(0,230,118,0.25)]",
      };
  }
}
