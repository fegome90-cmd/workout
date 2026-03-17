import type { PropsWithChildren } from 'react';
import { useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';

type NavItem = {
  description: string;
  label: string;
  to: string;
};

const navItems: Array<NavItem> = [
  { label: 'Dashboard', to: '/', description: 'Snapshot del bloque y lo que sigue.' },
  { label: 'Workout', to: '/workout', description: 'Sesion del dia, prep y trabajo principal.' },
  { label: 'Cycles', to: '/cycles', description: 'Mesociclos, focos y progresiones.' },
  { label: 'Metrics', to: '/metrics', description: 'Carga, adherencia y tendencias.' },
  { label: 'Library', to: '/library', description: 'Movimientos, complejos y notas.' },
  { label: 'Settings', to: '/settings', description: 'Preferencias, unidades e integraciones.' },
];

const routeTitles: Record<string, { copy: string; title: string }> = {
  '/': {
    title: 'Dashboard',
    copy: 'Un panel vivo para decidir hoy sin perder de vista el ciclo completo.',
  },
  '/workout': {
    title: 'Workout',
    copy: 'El entrenamiento del dia con suficiente estructura para crecer sin friccion.',
  },
  '/cycles': {
    title: 'Cycles',
    copy: 'La capa donde se arma la periodizacion antes de conectar la base de datos.',
  },
  '/metrics': {
    title: 'Metrics',
    copy: 'Lecturas rapidas de carga, consistencia y recuperacion para no entrenar a ciegas.',
  },
  '/library': {
    title: 'Library',
    copy: 'Una biblioteca de movimientos y plantillas para no reinventar bloques cada semana.',
  },
  '/settings': {
    title: 'Settings',
    copy: 'Preferencias y decisiones tecnicas para futuras integraciones con persistencia.',
  },
};

const topbarStats = [
  { label: 'Block', value: 'W1', tone: 'var(--yellow)' },
  { label: 'Focus', value: 'Power', tone: 'var(--orange)' },
  { label: 'Streak', value: '04', tone: 'var(--cyan)' },
];

export function WorkspaceShell({ children }: PropsWithChildren) {
  const location = useLocation();
  const meta = routeTitles[location.pathname] ?? routeTitles['/'];
  const [debugLayout, setDebugLayout] = useState(false);

  return (
    <div className="app-shell" data-debug-layout={debugLayout ? 'true' : 'false'}>
      <div className="shell-frame">
        <header className="shell-topbar" data-layout="topbar">
          <div className="topbar-brand">
            <span className="brand-kicker">Kettlebell Studio</span>
            <div>
              <h1 className="brand-title">90s Iron Lab</h1>
              <p className="brand-copy">
                Un workspace de entrenamiento para planificar, ejecutar y auditar bloques sin perder
                el pulso visual del programa.
              </p>
            </div>
          </div>

          <nav aria-label="Primary" className="primary-nav primary-nav--topbar">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
                to={item.to}
                end={item.to === '/'}
              >
                <strong>{item.label}</strong>
                <span>{item.description}</span>
              </NavLink>
            ))}
          </nav>

          <div className="topbar-tools">
            <button
              className="debug-toggle"
              type="button"
              onClick={() => setDebugLayout((currentValue) => !currentValue)}
            >
              Toggle Layout Debug
            </button>

            <div className="status-strip" aria-label="status summary">
              {topbarStats.map((stat) => (
                <div className="status-pill" key={stat.label} style={{ '--tone': stat.tone }}>
                  <strong>{stat.label}</strong>
                  <span>{stat.value}</span>
                </div>
              ))}
            </div>
          </div>

          {debugLayout ? <span className="debug-badge">Layout debug on</span> : null}
        </header>

        <main className="shell-main">
          <section className="layout-zone layout-zone--hero hero-panel" data-layout="hero">
            <span className="hero-kicker">Hero band</span>
            <h2 className="topbar-title">{meta.title}</h2>
            <p className="topbar-copy">{meta.copy}</p>
          </section>

          <section
            className="layout-zone layout-zone--controls section-card"
            data-layout="controls"
          >
            <div className="zone-head">
              <span className="surface-tag" style={{ '--tone': 'var(--cyan)' }}>
                Controls
              </span>
              <span className="zone-copy">Filtros, cambios de vista y selector de bloque.</span>
            </div>
            <div className="control-strip">
              <div className="mini-slab">
                <strong>Cycle</strong>
                <p>Base W1 / Intro block</p>
              </div>
              <div className="mini-slab">
                <strong>View</strong>
                <p>Daily / Weekly / Future</p>
              </div>
              <div className="mini-slab">
                <strong>Focus</strong>
                <p>Power / Skills / Recovery</p>
              </div>
            </div>
          </section>

          <div className="workspace-grid">
            <section className="layout-zone layout-zone--main" data-layout="main">
              {children}
            </section>

            <aside className="layout-zone layout-zone--aside section-card" data-layout="aside">
              <div className="zone-head">
                <span className="surface-tag" style={{ '--tone': 'var(--yellow)' }}>
                  Secondary rail
                </span>
                <span className="zone-copy">Ayudas operativas y contexto inmediato.</span>
              </div>
              <div className="sidebar-stack">
                <div className="mini-slab">
                  <strong>Now building</strong>
                  <p>
                    Frontend shell, tabs persistentes, datos mockeados y contratos listos para
                    backend.
                  </p>
                </div>
                <div className="mini-slab">
                  <strong>Next layer</strong>
                  <p>Timers, metricas, ciclos, base de datos y sincronizacion de carga.</p>
                </div>
                <div className="mini-slab">
                  <strong>Debug use</strong>
                  <p>Regiones nombradas y visualmente aisladas para diseño, QA y layout review.</p>
                </div>
              </div>
            </aside>
          </div>

          <section className="layout-zone layout-zone--support section-card" data-layout="support">
            <div className="zone-head">
              <span className="surface-tag" style={{ '--tone': 'var(--orange)' }}>
                Support modules
              </span>
              <span className="zone-copy">Historial, notas, vacios y modulos futuros.</span>
            </div>
            <div className="card-grid">
              <div className="micro-card">
                <h3>History slot</h3>
                <p>Ultimas sesiones, comparativas y adherencia reciente.</p>
              </div>
              <div className="micro-card">
                <h3>Notes slot</h3>
                <p>Notas tecnicas, decisiones del bloque y observaciones post-session.</p>
              </div>
            </div>
          </section>
        </main>
      </div>
    </div>
  );
}
