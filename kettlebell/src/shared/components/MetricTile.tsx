type MetricTileProps = {
  label: string;
  note: string;
  tone: 'cyan' | 'orange' | 'yellow';
  value: string;
};

export function MetricTile({ label, note, tone, value }: MetricTileProps) {
  return (
    <article className="metric-tile" data-tone={tone}>
      <p className="metric-label">{label}</p>
      <p className="metric-value">{value}</p>
      <p className="metric-note">{note}</p>
    </article>
  );
}
