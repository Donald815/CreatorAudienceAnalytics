import type { DashboardResponse } from "../types/dashboard";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api/v1";

export async function fetchDashboard(startDate: string, endDate: string, segment: string) {
  const params = new URLSearchParams({
    start_date: startDate,
    end_date: endDate,
    segment
  });
  const response = await fetch(`${API_BASE}/dashboard?${params.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to load dashboard data.");
  }
  return (await response.json()) as DashboardResponse;
}

export function buildCsvExportUrl(startDate: string, endDate: string, segment: string) {
  const params = new URLSearchParams({
    start_date: startDate,
    end_date: endDate,
    segment
  });
  return `${API_BASE}/export/csv?${params.toString()}`;
}
