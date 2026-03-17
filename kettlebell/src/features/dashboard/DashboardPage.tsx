import { MetricTile } from '../../shared/components/MetricTile';
import { SectionCard } from '../../shared/components/SectionCard';
import { workoutWeek } from '../workout/data/mockProgram';

const today = workoutWeek[0];

export function DashboardPage() {
  return (
    <div className="page-grid">
      <section className="hero-grid">
        <article className="hero-panel" data-accent="yellow">
          <span className="hero-kicker">Cycle snapshot</span>
          <h1 className="hero-heading">Train like a system, not like a mood.</h1>
          <p className="hero-copy">
            Este frontend queda listo para crecer a timers, metricas, estadisticas y rutinas por
            ciclo sin rehacer la navegacion ni la capa visual.
          </p>

          <div className="hero-badges">
            <MetricTile label="Today" value={today.label} note={today.focus} tone="yellow" />
            <MetricTile
              label="Prep"
              value="McGill"
              note="Siempre visible antes del trabajo."
              tone="cyan"
            />
            <MetricTile
              label="Data"
              value="Mocked"
              note="Contrato listo para persistencia."
              tone="orange"
            />
          </div>
        </article>

        <article className="hero-panel" data-accent="orange">
          <span className="hero-kicker">Ready next</span>
          <h2 className="section-heading">What ships after shell</h2>
          <p className="section-copy">
            Persistencia, planner de ciclos, templates de workout, captura de pesos y dashboard de
            adherencia.
          </p>
          <div className="timeline">
            <article className="timeline-item">
              <span style={{ '--tone': 'var(--yellow)' }}>01</span>
              <h3>Timers</h3>
              <p>EMOM, intervalos y secuencias guiadas en la misma sesion.</p>
            </article>
            <article className="timeline-item">
              <span style={{ '--tone': 'var(--orange)' }}>02</span>
              <h3>Metrics</h3>
              <p>Carga, volumen, RPE y consistencia semanal sin hojas paralelas.</p>
            </article>
            <article className="timeline-item">
              <span style={{ '--tone': 'var(--cyan)' }}>03</span>
              <h3>Cycles</h3>
              <p>Bloques con metas, reglas de progresion y planificaciones futuras.</p>
            </article>
          </div>
        </article>
      </section>

      <div className="metric-grid">
        <MetricTile
          label="Workouts queued"
          value="12"
          note="4 semanas simuladas listas para probar."
          tone="yellow"
        />
        <MetricTile
          label="Tracked metrics"
          value="08"
          note="Estructura pensada para crecer sin friccion."
          tone="orange"
        />
        <MetricTile
          label="Navigation depth"
          value="06"
          note="Tabs principales persistentes y escalables."
          tone="cyan"
        />
      </div>

      <div className="card-grid">
        <SectionCard
          eyebrow="Today"
          title="Daily session"
          tag={
            <span className="surface-tag" style={{ '--tone': today.color }}>
              {today.label}
            </span>
          }
        >
          <p className="section-copy">
            {today.focus}. Abre el tab de Workout para entrar al flujo del dia y editar la sesion
            mas adelante sin cambiar de pantalla mental.
          </p>
        </SectionCard>

        <SectionCard eyebrow="Architecture" title="Future database fit">
          <p className="section-copy">
            El shell separa features, data mockeada y shared UI. Cuando conectemos backend la ruta y
            el layout sobreviven; solo cambia la fuente de datos.
          </p>
        </SectionCard>
      </div>
    </div>
  );
}
