import { useEffect, useState } from "react";

import { fetchDashboard } from "../api/client";
import type { DashboardResponse } from "../types/dashboard";

export function useDashboard(startDate: string, endDate: string, segment: string) {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);

    fetchDashboard(startDate, endDate, segment)
      .then((payload) => {
        if (active) {
          setData(payload);
        }
      })
      .catch((reason: Error) => {
        if (active) {
          setError(reason.message);
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [endDate, segment, startDate]);

  return { data, loading, error };
}
