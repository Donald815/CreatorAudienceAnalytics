import { Suspense, lazy, useState } from "react";

import { buildCsvExportUrl } from "./api/client";
import { MetricCard } from "./components/MetricCard";
import { useDashboard } from "./hooks/useDashboard";

const BreakdownChart = lazy(() =>
  import("./components/BreakdownChart").then((module) => ({ default: module.BreakdownChart }))
);

const today = new Date();
const endDefault = today.toISOString().slice(0, 10);
const startDate = new Date(today);
startDate.setDate(today.getDate() - 29);
const startDefault = startDate.toISOString().slice(0, 10);

function prettify(key: string) {
  return key.charAt(0).toUpperCase() + key.slice(1);
}

export default function App() {
  const [start, setStart] = useState(startDefault);
  const [end, setEnd] = useState(endDefault);
  const [segment, setSegment] = useState("All Traffic");
  const { data, loading, error } = useDashboard(start, end, segment);

  const csvUrl = buildCsvExportUrl(start, end, segment);

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Audience Intelligence Prototype</p>
          <h1>Clear demographic signals from your website traffic.</h1>
          <p className="hero-copy">
            This prototype focuses on web analytics only, with connectors and storage shaped so
            future social and email sources can plug in without a rewrite.
          </p>
        </div>
        <div className="hero-actions">
          <a className="button button--primary" href={csvUrl}>
            Export CSV
          </a>
          <button className="button button--secondary" onClick={() => window.print()}>
            Export PDF
          </button>
        </div>
      </section>

      <section className="panel filters">
        <div className="field">
          <label htmlFor="start-date">Start date</label>
          <input id="start-date" type="date" value={start} onChange={(event) => setStart(event.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="end-date">End date</label>
          <input id="end-date" type="date" value={end} onChange={(event) => setEnd(event.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="segment">Traffic segment</label>
          <select id="segment" value={segment} onChange={(event) => setSegment(event.target.value)}>
            {(data?.available_segments ?? ["All Traffic"]).map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>
        <div className="sync-pill">
          <span>Source: {data?.source ?? "loading"}</span>
          <span>Last sync: {data?.last_sync?.finished_at ? new Date(data.last_sync.finished_at).toLocaleString() : "pending"}</span>
        </div>
      </section>

      {loading ? <section className="panel">Loading dashboard...</section> : null}
      {error ? <section className="panel panel--error">{error}</section> : null}

      {data ? (
        <>
          <section className="metric-grid">
            <MetricCard label="Users" value={data.totals.users} accent="linear-gradient(135deg, #0f766e, #14b8a6)" />
            <MetricCard label="Sessions" value={data.totals.sessions} accent="linear-gradient(135deg, #f97316, #fb923c)" />
            <MetricCard
              label="Engaged Sessions"
              value={data.totals.engaged_sessions}
              accent="linear-gradient(135deg, #0891b2, #38bdf8)"
            />
          </section>

          <section className="chart-grid">
            {Object.entries(data.breakdowns).map(([key, items], index) => (
              <Suspense key={key} fallback={<section className="panel">Loading {prettify(key)} chart...</section>}>
                <BreakdownChart
                  title={`${prettify(key)} Breakdown`}
                  data={items}
                  variant={index % 2 === 0 ? "bar" : "pie"}
                />
              </Suspense>
            ))}
          </section>
        </>
      ) : null}
    </main>
  );
}
