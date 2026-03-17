import { useState } from 'react';
import { SectionCard } from '../../shared/components/SectionCard';
import { tagTones, workoutWeek } from './data/mockProgram';

export function WorkoutPage() {
  const [activeIndex, setActiveIndex] = useState(0);
  const activeDay = workoutWeek[activeIndex];

  return (
    <div className="page-grid">
      <section className="hero-grid">
        <article className="hero-panel" data-accent="yellow">
          <span className="hero-kicker">Workout</span>
          <h1 className="hero-heading">Today&apos;s flow</h1>
          <p className="hero-copy">
            La sesion diaria vive aqui: selector de dia, orden del bloque, prep y espacio claro para
            sumar timers, pesos y notas cuando la capa de datos entre en juego.
          </p>

          <div className="tab-strip" aria-label="training days">
            {workoutWeek.map((day, index) => (
              <button
                key={day.day}
                className={`day-tab${index === activeIndex ? ' active' : ''}`}
                style={{ '--tone': day.color }}
                type="button"
                onClick={() => setActiveIndex(index)}
              >
                <strong>{day.day}</strong>
                <span>{day.label}</span>
              </button>
            ))}
          </div>
        </article>

        <article className="hero-panel" data-accent="orange">
          <span className="hero-kicker">Selected day</span>
          <h2 className="section-heading">{activeDay.label}</h2>
          <p className="section-copy">
            {activeDay.focus}. Mood: {activeDay.mood}. Este panel puede evolucionar luego a reloj,
            warmup checklist y carga registrada.
          </p>
          <div className="hero-badges">
            <div className="micro-card">
              <h3>{activeDay.work.length} blocks</h3>
              <p>Trabajo principal ya secuenciado para la sesion.</p>
            </div>
            <div className="micro-card">
              <h3>{activeDay.prep.length} prep drills</h3>
              <p>Activacion visible sin esconder la parte importante del workout.</p>
            </div>
            <div className="micro-card">
              <h3>Future ready</h3>
              <p>Timers, pesos y check-ins pueden entrar aqui sin rehacer layout.</p>
            </div>
          </div>
        </article>
      </section>

      <section className="workout-grid">
        <SectionCard
          eyebrow="Execution"
          title="Workout"
          tag={
            <span className="surface-tag" style={{ '--tone': activeDay.color }}>
              {activeDay.focus}
            </span>
          }
        >
          <div className="exercise-list">
            {activeDay.work.map((block, index) => (
              <article className="exercise-row" key={block.name}>
                <div className="exercise-index" style={{ '--tone': tagTones[block.tag] }}>
                  {index + 1}
                </div>
                <div>
                  <strong>{block.name}</strong>
                  <span>{block.detail}</span>
                </div>
                <div className="surface-tag" style={{ '--tone': tagTones[block.tag] }}>
                  {block.tag}
                </div>
              </article>
            ))}
          </div>
        </SectionCard>

        <SectionCard eyebrow="Prep" title="McGill Big 3">
          <div className="prep-list">
            {activeDay.prep.map((exercise) => (
              <article className="prep-row" key={exercise.name}>
                <strong>{exercise.name}</strong>
                <span className="prep-pill">{exercise.sets}</span>
                <span className="prep-pill" style={{ '--tone': 'var(--cyan)' }}>
                  {exercise.reps}
                </span>
                <p>{exercise.note}</p>
              </article>
            ))}
          </div>
        </SectionCard>
      </section>
    </div>
  );
}
