import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: Date): string {
  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(date);
}

export function formatNumber(num: number, decimals = 1): string {
  if (num >= 1_000_000) return `${(num / 1_000_000).toFixed(decimals)}M`;
  if (num >= 1_000) return `${(num / 1_000).toFixed(decimals)}K`;
  return num.toFixed(decimals);
}

export function ndviColor(ndvi: number): string {
  if (ndvi < 0.1) return "#ef4444";
  if (ndvi < 0.2) return "#f97316";
  if (ndvi < 0.3) return "#eab308";
  if (ndvi < 0.5) return "#84cc16";
  if (ndvi < 0.7) return "#22c55e";
  return "#16a34a";
}

export function healthColor(score: number): string {
  if (score < 30) return "#ef4444";
  if (score < 50) return "#f97316";
  if (score < 70) return "#eab308";
  if (score < 85) return "#84cc16";
  return "#22c55e";
}

export function moistureColor(moisture: number): string {
  if (moisture < 20) return "#ef4444";
  if (moisture < 40) return "#f97316";
  if (moisture < 60) return "#eab308";
  if (moisture < 80) return "#22c55e";
  return "#3b82f6";
}
