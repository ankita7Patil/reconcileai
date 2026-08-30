export const API = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

export function inr(value = 0) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);
}

export async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || "Request failed");
  }
  return res.json();
}

export function statusTone(status: string): "emerald" | "rose" | "amber" | "slate" {
  if (status.includes("matched")) return "emerald";
  if (status.includes("missing") || status.includes("mismatch") || status.includes("duplicate")) return "rose";
  if (status.includes("delayed") || status.includes("multiple") || status.includes("partial")) return "amber";
  return "slate";
}

export const CHART_COLORS = ["#14b8a6","#818cf8","#f59e0b","#ef4444","#22c55e","#06b6d4","#a855f7"];
