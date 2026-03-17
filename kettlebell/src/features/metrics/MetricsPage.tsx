import { MetricTile } from '../../shared/components/MetricTile';
import { SectionCard } from '../../shared/components/SectionCard';

export function MetricsPage() {
  return (
    <div className="page-grid">
      <section className="hero-grid">
        <article className="hero-panel" data-accent="cyan">
          <span className="hero-kicker">Metrics</span>
          <h1 className="hero-heading">Read the block before it breaks.</h1>
          <p className="hero-copy">
            Esta seccion esta pensada para volumen, adherencia, consistencia y recuperacion. El
            layout ya soporta tarjetas y series temporales sin parecer dashboard generico.
          </p>
        </article>

        <div className="metric-grid">
          <MetricTile label="Volume" value="4.2k" note="Mock load por semana." tone="yellow" />
          <MetricTile
            label="Adherence"
            value="91%"
            note="Asistencia esperada del bloque."
            tone="orange"
          />
          <MetricTile
            label="Readiness"
            value="7.8"
            note="Espacio para score subjetivo y HRV."
            tone="cyan"
          />
        </div>
      </section>

      <SectionCard eyebrow="Coming soon" title="Metrics board">
        <div className="empty-state">
          <div>
            <strong>Series, trends and alerts.</strong>
            <span>Graficos, comparativas de ciclo y alertas de sobrecarga se integran aqui.</span>
          </div>
        </div>
      </SectionCard>
    </div>
  );
}
