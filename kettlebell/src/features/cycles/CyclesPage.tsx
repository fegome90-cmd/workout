import { SectionCard } from '../../shared/components/SectionCard';

export function CyclesPage() {
  return (
    <div className="page-grid">
      <section className="hero-grid">
        <article className="hero-panel" data-accent="orange">
          <span className="hero-kicker">Cycles</span>
          <h1 className="hero-heading">Blocks, not random weeks.</h1>
          <p className="hero-copy">
            Aqui va la capa de periodizacion. El shell ya esta listo para sostener mesociclos,
            objetivos y reglas de progresion sin mutar la navegacion principal.
          </p>
        </article>

        <article className="hero-panel" data-accent="yellow">
          <span className="hero-kicker">Planned model</span>
          <div className="timeline">
            <article className="timeline-item">
              <span style={{ '--tone': 'var(--yellow)' }}>Build</span>
              <h3>Foundation</h3>
              <p>Volumen tecnico, calidad y reintegro.</p>
            </article>
            <article className="timeline-item">
              <span style={{ '--tone': 'var(--orange)' }}>Push</span>
              <h3>Load</h3>
              <p>Incrementos por bloque, no por ansiedad.</p>
            </article>
            <article className="timeline-item">
              <span style={{ '--tone': 'var(--cyan)' }}>Reset</span>
              <h3>Deload</h3>
              <p>Recuperacion programada y lectura de metricas.</p>
            </article>
          </div>
        </article>
      </section>

      <SectionCard eyebrow="Future module" title="Cycle planner">
        <div className="empty-state">
          <div>
            <strong>Cycle planner lands here.</strong>
            <span>Mesociclos, reglas de subida, semanas foco y duplicacion de templates.</span>
          </div>
        </div>
      </SectionCard>
    </div>
  );
}
