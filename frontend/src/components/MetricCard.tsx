type MetricCardProps = {
  label: string;
  value: number;
  accent: string;
};

export function MetricCard({ label, value, accent }: MetricCardProps) {
  return (
    <article className="metric-card">
      <span className="metric-card__accent" style={{ background: accent }} />
      <p>{label}</p>
      <strong>{value.toLocaleString()}</strong>
    </article>
  );
}
