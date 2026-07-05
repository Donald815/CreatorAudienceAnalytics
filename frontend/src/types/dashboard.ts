export type BreakdownItem = {
  label: string;
  users: number;
  sessions: number;
  engaged_sessions: number;
};

export type SyncRun = {
  id: number;
  source: string;
  started_at: string;
  finished_at: string | null;
  status: string;
  message: string | null;
  rows_loaded: number;
};

export type DashboardResponse = {
  source: string;
  start_date: string;
  end_date: string;
  selected_segment: string;
  available_segments: string[];
  totals: {
    users: number;
    sessions: number;
    engaged_sessions: number;
  };
  breakdowns: Record<string, BreakdownItem[]>;
  last_sync: SyncRun | null;
};
