import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

import type { BreakdownItem } from "../types/dashboard";

type BreakdownChartProps = {
  title: string;
  data: BreakdownItem[];
  variant?: "bar" | "pie";
};

const COLORS = ["#0f766e", "#f97316", "#0891b2", "#84cc16", "#e11d48", "#7c3aed"];

export function BreakdownChart({ title, data, variant = "bar" }: BreakdownChartProps) {
  return (
    <section className="panel">
      <div className="panel__header">
        <h3>{title}</h3>
        <span>{data.reduce((sum, item) => sum + item.users, 0).toLocaleString()} users</span>
      </div>
      <div className="chart-shell">
        <ResponsiveContainer width="100%" height={320}>
          {variant === "pie" ? (
            <PieChart>
              <Pie data={data} dataKey="users" nameKey="label" innerRadius={64} outerRadius={110}>
                {data.map((item, index) => (
                  <Cell key={item.label} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          ) : (
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#d7e3ee" />
              <XAxis dataKey="label" tick={{ fill: "#33506b", fontSize: 12 }} />
              <YAxis tick={{ fill: "#33506b", fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="users" radius={[10, 10, 0, 0]}>
                {data.map((item, index) => (
                  <Cell key={item.label} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </section>
  );
}
