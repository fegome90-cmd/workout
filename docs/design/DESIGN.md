import { useState } from "react";

const schedule = [
  {
    day: "DIA 1",
    label: "Workout A",
    tag: "Torso / Estabilidad",
    color: "#E8FF47",
    mood: "Entrada fuerte",
    mcgill: [
      { name: "McGill Curl-up", sets: "3", reps: "8/6/4", note: "Espalda baja neutral, no crunches" },
      { name: "Side Plank", sets: "3/lado", reps: "10s hold", note: "Progresa a 20-30s" },
      { name: "Bird Dog", sets: "3", reps: "8/lado", note: "Pausa 2s en extension" },
    ],
    work: [
      { name: "Everest Complex", detail: "3 sets - DL, Clean, Squat, Jerk, OH Squat x4 ciclos", tag: "HEAVY" },
      { name: "DBL Snatch -> TGU", detail: "20 min clock - 3 snatches -> 1 TGU L/R, sin soltar", tag: "MAIN" },
      { name: "Inverse Ladders", detail: "Pushup -> Renegade Row (6->1 / 1->6)", tag: "FINISHER" },
    ],
  },
  {
    day: "DIA 2",
    label: "Workout B",
    tag: "Cadera / Pull / Long Cycle",
    color: "#FF6B35",
    mood: "Volumen tecnico",
    mcgill: [
      { name: "McGill Curl-up", sets: "3", reps: "8/6/4", note: "Manten lumbar en neutro" },
      { name: "Side Plank", sets: "3/lado", reps: "10-15s hold", note: "Codo bajo hombro" },
      { name: "Bird Dog", sets: "3", reps: "8/lado", note: "No rotar pelvis" },
    ],
    work: [
      { name: "Outside Legs DBL Swings", detail: "4x6-8 - peso pesado", tag: "HEAVY" },
      { name: "DBL Long Cycle EMOM", detail: "20 min - 4-5 reps/min (Clean + Jerk)", tag: "MAIN" },
      { name: "Leg Lava Complex", detail: "2 rounds - Lightning Complex inside (Somersault Squat + RDL)", tag: "FINISHER" },
    ],
  },
  {
    day: "DIA 3",
    label: "REST",
    tag: "Recuperacion activa",
    color: "#4ECDC4",
    mood: "Bajar revoluciones",
    mcgill: [
      { name: "McGill Curl-up", sets: "2", reps: "6/4/2", note: "Dosis minima efectiva" },
      { name: "Side Plank", sets: "2/lado", reps: "15-20s hold", note: "Dia de trabajo bajo" },
      { name: "Bird Dog", sets: "2", reps: "6/lado", note: "Foco en respiracion" },
    ],
    work: [
      { name: "Caminata 20-30 min", detail: "Paso moderado, respiracion nasal", tag: "MOVILIDAD" },
      { name: "Hip Mobility Flow", detail: "5 min - 90/90, piriforme, psoas", tag: "MOVILIDAD" },
      { name: "Foam Roll", detail: "Toracica, IT band, pantorrillas", tag: "RECUPERACION" },
    ],
  },
  {
    day: "DIA 4",
    label: "Workout C",
    tag: "Piernas / Press",
    color: "#E8FF47",
    mood: "Pierna y presion",
    mcgill: [
      { name: "McGill Curl-up", sets: "3", reps: "8/6/4", note: "Antes de rack squats" },
      { name: "Side Plank", sets: "3/lado", reps: "15s hold", note: "Progresion semana 2" },
      { name: "Bird Dog", sets: "3", reps: "8/lado", note: "Control escapular" },
    ],
    work: [
      { name: "DBL KB Rack Squats", detail: "4x6-8 - peso pesado", tag: "HEAVY" },
      { name: "Tyler's W Complex", detail: "AMRAP 30s / 1min rest / 3-4 rounds", tag: "MAIN" },
      { name: "DBL Shoulder Press Dropset", detail: "6 sets: Push Press x2 -> Strict Press x8", tag: "MAIN" },
      { name: "The Extinguisher", detail: "Deadstop swings 5->1 / 5 Somersault Squats", tag: "FINISHER" },
    ],
  },
  {
    day: "DIA 5",
    label: "Workout D",
    tag: "Espalda / Snatch / Accesorios",
    color: "#FF6B35",
    mood: "Cierre con agarre",
    mcgill: [
      { name: "McGill Curl-up", sets: "3", reps: "8/6/4", note: "Post hip mobility" },
      { name: "Side Plank", sets: "3/lado", reps: "15-20s hold", note: "Ultimo dia de la semana" },
      { name: "Bird Dog", sets: "3", reps: "8/lado", note: "Activacion gluteo medio" },
    ],
    work: [
      { name: "Heavy One Arm Row Ladder", detail: "3 sets - (3R/L, 2R/L, 1R/L = 1 set)", tag: "HEAVY" },
      { name: "DBL Bent Over Rows", detail: "5x8 reps", tag: "MAIN" },
      { name: "EMOM x16", detail: "Odd: 7 KB Pullovers / Even: DBL Half Snatches 3-4 reps", tag: "MAIN" },
      { name: "OH Hold Stability", detail: "8 min clock - maximo tiempo overhead posible", tag: "FINISHER" },
    ],
  },
  {
    day: "DIA 6-7",
    label: "REST TOTAL",
    tag: "Fuera del gym",
    color: "#4ECDC4",
    mood: "Recargar",
    mcgill: [
      { name: "McGill Curl-up", sets: "1-2", reps: "6/4", note: "Opcional - mantenimiento" },
      { name: "Side Plank", sets: "1/lado", reps: "20s hold", note: "Si hay molestia lumbar, aumentar" },
      { name: "Bird Dog", sets: "1", reps: "5/lado", note: "Solo si te apetece" },
    ],
    work: [
      { name: "Sueno + nutricion", detail: "Prioridad uno de comeback", tag: "RECUPERACION" },
      { name: "Caminata opcional", detail: "Sin estructura, disfruta", tag: "MOVILIDAD" },
    ],
  },
];

const tagColors = {
  HEAVY: "#FF6B35",
  MAIN: "#E8FF47",
  FINISHER: "#FF3366",
  MOVILIDAD: "#4ECDC4",
  RECUPERACION: "#9B59B6",
};

const weeklyStats = [
  { label: "Bloques", value: "4", tone: "#E8FF47" },
  { label: "Resets", value: "2", tone: "#4ECDC4" },
  { label: "McGill", value: "Diario", tone: "#FF6B35" },
];

const styles = `
  :root {
    --ink: #000000;
    --paper: #fcfaf8;
    --paper-alt: #f4efe7;
    --surface: #fff8d8;
    --muted: #534f47;
    --grid: rgba(0, 0, 0, 0.12);
    --shadow-sm: 4px 4px 0 0 #000;
    --shadow-lg: 8px 8px 0 0 #000;
  }

  * {
    box-sizing: border-box;
  }

  body {
    margin: 0;
  }

  .kb-shell {
    min-height: 100vh;
    color: var(--ink);
    font-family: "Arial Black", Impact, sans-serif;
    background:
      linear-gradient(90deg, transparent 0, transparent calc(100% - 4px), rgba(0, 0, 0, 0.08) calc(100% - 4px), rgba(0, 0, 0, 0.08) 100%),
      linear-gradient(var(--grid) 1px, transparent 1px),
      linear-gradient(90deg, var(--grid) 1px, transparent 1px),
      linear-gradient(135deg, #fffae9 0%, #ffd84d 35%, #ff9e5d 65%, #ff6b35 100%);
    background-size: 100% 100%, 32px 32px, 32px 32px, 100% 100%;
    padding: 24px;
  }

  .kb-frame {
    max-width: 1240px;
    margin: 0 auto;
    display: grid;
    gap: 24px;
  }

  .kb-card,
  .kb-tab,
  .kb-chip,
  .kb-box {
    border: 2px solid var(--ink);
    border-radius: 0;
  }

  .kb-hero {
    display: grid;
    grid-template-columns: 1.6fr 0.9fr;
    gap: 24px;
    align-items: stretch;
  }

  .kb-heroMain,
  .kb-heroSide,
  .kb-panel,
  .kb-note,
  .kb-planCard,
  .kb-prepRow {
    background: var(--paper);
    border: 2px solid var(--ink);
    border-radius: 0;
    box-shadow: var(--shadow-lg);
  }

  .kb-heroMain {
    padding: 24px;
    display: grid;
    gap: 24px;
  }

  .kb-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 8px 12px;
    background: #4ecdc4;
    border: 2px solid var(--ink);
    box-shadow: var(--shadow-sm);
    text-transform: uppercase;
    font-size: 12px;
    letter-spacing: 0.12em;
  }

  .kb-titleRow {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 24px;
  }

  .kb-title {
    margin: 0;
    font-size: clamp(40px, 6vw, 88px);
    line-height: 0.9;
    text-transform: uppercase;
    max-width: 9ch;
  }

  .kb-subtitle {
    margin: 0;
    max-width: 46ch;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 16px;
    line-height: 1.5;
    color: var(--muted);
    font-weight: 700;
  }

  .kb-week {
    min-width: 220px;
    padding: 16px;
    background: #e8ff47;
    border: 2px solid var(--ink);
    box-shadow: var(--shadow-sm);
    text-transform: uppercase;
  }

  .kb-week strong,
  .kb-week span {
    display: block;
  }

  .kb-week strong {
    font-size: 20px;
    margin-bottom: 8px;
  }

  .kb-week span {
    font-size: 12px;
    letter-spacing: 0.12em;
  }

  .kb-stats {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
  }

  .kb-stat {
    padding: 16px;
    background: var(--paper-alt);
    border: 2px solid var(--ink);
    box-shadow: var(--shadow-sm);
  }

  .kb-statLabel {
    display: block;
    font-size: 11px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    margin-bottom: 8px;
  }

  .kb-statValue {
    display: inline-block;
    padding: 8px 12px;
    background: var(--tone, #e8ff47);
    border: 2px solid var(--ink);
    font-size: 24px;
    line-height: 1;
  }

  .kb-heroSide {
    padding: 24px;
    display: grid;
    gap: 16px;
    align-content: start;
    background:
      linear-gradient(180deg, rgba(255, 255, 255, 0.28), rgba(255, 255, 255, 0)),
      #fcfaf8;
  }

  .kb-sideLabel {
    margin: 0;
    font-size: 12px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
  }

  .kb-sideDay {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 12px 16px;
    background: var(--accent);
    border: 2px solid var(--ink);
    box-shadow: var(--shadow-sm);
    font-size: 28px;
  }

  .kb-sideTitle {
    margin: 0;
    font-size: 34px;
    text-transform: uppercase;
    line-height: 0.95;
  }

  .kb-sideTag {
    margin: 0;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 15px;
    line-height: 1.5;
    color: var(--muted);
    font-weight: 700;
  }

  .kb-sideMood {
    padding: 12px 16px;
    background: #ffded0;
    border: 2px solid var(--ink);
    box-shadow: var(--shadow-sm);
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  .kb-tabs {
    display: flex;
    gap: 16px;
    overflow-x: auto;
    padding-bottom: 8px;
  }

  .kb-daily {
    display: grid;
    grid-template-columns: minmax(0, 1.2fr) minmax(0, 1.8fr);
    gap: 24px;
    align-items: stretch;
  }

  .kb-dailyLead,
  .kb-dailyQueue {
    background: var(--paper);
    border: 2px solid var(--ink);
    border-radius: 0;
    box-shadow: var(--shadow-lg);
    padding: 24px;
  }

  .kb-dailyLead {
    display: grid;
    gap: 16px;
    background:
      linear-gradient(180deg, rgba(255, 214, 92, 0.45), rgba(255, 255, 255, 0)),
      var(--paper);
  }

  .kb-dailyLabel {
    margin: 0;
    font-size: 12px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
  }

  .kb-dailyTitle {
    margin: 0;
    font-size: clamp(28px, 4vw, 54px);
    line-height: 0.92;
    text-transform: uppercase;
    max-width: 10ch;
  }

  .kb-dailyText {
    margin: 0;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 16px;
    line-height: 1.55;
    color: var(--muted);
    font-weight: 700;
  }

  .kb-dailyQueue {
    display: grid;
    gap: 12px;
    align-content: start;
  }

  .kb-dailyQueueItem {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 12px;
    align-items: center;
    padding: 12px 16px;
    background: #f4efe7;
    border: 2px solid var(--ink);
    box-shadow: 2px 2px 0 0 #000;
  }

  .kb-dailyIndex {
    width: 40px;
    height: 40px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--accent, #e8ff47);
    border: 2px solid var(--ink);
    font-size: 14px;
  }

  .kb-dailyQueueItem strong,
  .kb-dailyQueueItem span {
    display: block;
  }

  .kb-dailyQueueItem strong {
    font-size: 14px;
    text-transform: uppercase;
    line-height: 1.1;
  }

  .kb-dailyQueueItem span {
    margin-top: 4px;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    color: var(--muted);
    font-weight: 700;
    line-height: 1.35;
  }

  .kb-tab {
    appearance: none;
    min-width: 116px;
    padding: 16px;
    background: #fcfaf8;
    box-shadow: var(--shadow-sm);
    color: var(--ink);
    cursor: pointer;
    text-transform: uppercase;
    font: inherit;
    transition: transform 120ms ease, box-shadow 120ms ease, background 120ms ease;
  }

  .kb-tab:hover {
    transform: translate(2px, 2px);
    box-shadow: 2px 2px 0 0 #000;
  }

  .kb-tab:active {
    transform: translate(4px, 4px);
    box-shadow: 0 0 0 0 #000;
  }

  .kb-tab.is-active {
    background: var(--accent);
  }

  .kb-tab small,
  .kb-tab strong {
    display: block;
  }

  .kb-tab small {
    margin-top: 8px;
    font-size: 11px;
    font-family: "Helvetica Neue", Arial, sans-serif;
    line-height: 1.3;
    color: rgba(0, 0, 0, 0.68);
    font-weight: 700;
  }

  .kb-main {
    display: grid;
    grid-template-columns: minmax(0, 1.45fr) minmax(280px, 0.75fr);
    gap: 24px;
    align-items: start;
  }

  .kb-panel {
    padding: 24px;
    display: grid;
    gap: 20px;
  }

  .kb-panelHead {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
  }

  .kb-panelTitle {
    margin: 0;
    font-size: 28px;
    text-transform: uppercase;
    line-height: 0.95;
  }

  .kb-chip {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 8px 12px;
    background: var(--chip, #e8ff47);
    box-shadow: 2px 2px 0 0 #000;
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 0.14em;
  }

  .kb-prepList,
  .kb-workList {
    display: grid;
    gap: 16px;
  }

  .kb-prepRow {
    padding: 16px;
    display: grid;
    grid-template-columns: minmax(0, 1.3fr) repeat(2, minmax(88px, 0.4fr)) minmax(0, 1fr);
    gap: 16px;
    align-items: center;
    background: #f4efe7;
    box-shadow: var(--shadow-sm);
  }

  .kb-prepName {
    margin: 0;
    font-size: 18px;
    text-transform: uppercase;
    line-height: 1.05;
  }

  .kb-pill {
    display: inline-flex;
    justify-content: center;
    align-items: center;
    min-height: 44px;
    padding: 8px 12px;
    border: 2px solid var(--ink);
    background: #ffffff;
    text-transform: uppercase;
    font-size: 12px;
    line-height: 1.1;
    text-align: center;
  }

  .kb-pill.is-accent {
    background: #4ecdc4;
  }

  .kb-prepNote {
    margin: 0;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 14px;
    line-height: 1.45;
    color: var(--muted);
    font-weight: 700;
  }

  .kb-planCard {
    padding: 20px;
    display: grid;
    gap: 16px;
    box-shadow: var(--shadow-sm);
  }

  .kb-planTop {
    display: grid;
    grid-template-columns: auto 1fr auto;
    gap: 16px;
    align-items: start;
  }

  .kb-planTitle {
    margin: 0;
    font-size: 20px;
    text-transform: uppercase;
    line-height: 0.95;
  }

  .kb-planText {
    margin: 0;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 15px;
    line-height: 1.5;
    color: var(--muted);
    font-weight: 700;
  }

  .kb-check {
    width: 28px;
    height: 28px;
    background: #ffffff;
    border: 2px solid var(--ink);
    box-shadow: 2px 2px 0 0 #000;
  }

  .kb-note {
    padding: 24px;
    display: grid;
    gap: 16px;
  }

  .kb-noteTitle {
    margin: 0;
    font-size: 24px;
    text-transform: uppercase;
    line-height: 0.95;
  }

  .kb-noteText {
    margin: 0;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 15px;
    line-height: 1.6;
    color: var(--muted);
    font-weight: 700;
  }

  .kb-ruleList {
    display: grid;
    gap: 12px;
  }

  .kb-rule {
    padding: 12px 16px;
    background: #f4efe7;
    border: 2px solid var(--ink);
    box-shadow: 2px 2px 0 0 #000;
    font-size: 12px;
    text-transform: uppercase;
    line-height: 1.4;
  }

  @media (max-width: 1024px) {
    .kb-hero,
    .kb-daily,
    .kb-main,
    .kb-titleRow,
    .kb-planTop,
    .kb-prepRow {
      grid-template-columns: 1fr;
    }

    .kb-titleRow {
      display: grid;
    }

    .kb-week {
      min-width: 0;
    }
  }

  @media (max-width: 720px) {
    .kb-shell {
      padding: 16px;
    }

    .kb-heroMain,
    .kb-heroSide,
    .kb-panel,
    .kb-note {
      padding: 16px;
    }

    .kb-stats {
      grid-template-columns: 1fr;
    }

    .kb-tab {
      min-width: 104px;
      padding: 12px;
    }

    .kb-panelHead {
      align-items: flex-start;
      flex-direction: column;
    }
  }
`;

export default function App() {
  const [active, setActive] = useState(0);
  const day = schedule[active];

  return (
    <>
      <style>{styles}</style>
      <div className="kb-shell">
        <div className="kb-frame">
          <section className="kb-hero">
            <div className="kb-heroMain">
              <div className="kb-eyebrow">
                <span>Comeback Protocol</span>
                <span>KBOMG Vol.2 + McGill Big 3</span>
              </div>

              <div className="kb-titleRow">
                <div>
                  <h1 className="kb-title">Vuelta a los Fierros</h1>
                  <p className="kb-subtitle">
                    Planner de reentrada con bloques pesados, resets conscientes y una capa diaria de higiene lumbar.
                  </p>
                </div>

                <div className="kb-week">
                  <strong>Semanas 1-2</strong>
                  <span>Post EEO-2025</span>
                  <span>Objetivo: volver con estructura, no con ego</span>
                </div>
              </div>

              <div className="kb-stats">
                {weeklyStats.map((stat) => (
                  <div className="kb-stat" key={stat.label} style={{ "--tone": stat.tone }}>
                    <span className="kb-statLabel">{stat.label}</span>
                    <span className="kb-statValue">{stat.value}</span>
                  </div>
                ))}
              </div>
            </div>

            <aside className="kb-heroSide" style={{ "--accent": day.color }}>
              <p className="kb-sideLabel">Dia activo</p>
              <div className="kb-sideDay">{day.day}</div>
              <h2 className="kb-sideTitle">{day.label}</h2>
              <p className="kb-sideTag">{day.tag}</p>
              <div className="kb-sideMood">{day.mood}</div>
            </aside>
          </section>

          <nav className="kb-tabs" aria-label="Seleccion de dias">
            {schedule.map((item, index) => (
              <button
                key={item.day}
                type="button"
                className={`kb-tab ${active === index ? "is-active" : ""}`}
                style={{ "--accent": item.color }}
                onClick={() => setActive(index)}
                aria-pressed={active === index}
              >
                <strong>{item.day}</strong>
                <small>{item.label}</small>
              </button>
            ))}
          </nav>

          <section className="kb-daily">
            <div className="kb-dailyLead">
              <p className="kb-dailyLabel">Workout diario</p>
              <h3 className="kb-dailyTitle">Hoy toca {day.label}</h3>
              <p className="kb-dailyText">
                {day.work.length} bloques en secuencia para {day.tag.toLowerCase()}. Empieza por la pieza pesada,
                sostiene el bloque principal y cierra con un finisher limpio.
              </p>
              <span className="kb-chip" style={{ "--chip": day.color, width: "fit-content" }}>
                {day.mood}
              </span>
            </div>

            <div className="kb-dailyQueue">
              {day.work.map((exercise, index) => (
                <div className="kb-dailyQueueItem" key={exercise.name} style={{ "--accent": tagColors[exercise.tag] || day.color }}>
                  <div className="kb-dailyIndex">{index + 1}</div>
                  <div>
                    <strong>{exercise.name}</strong>
                    <span>{exercise.tag} · {exercise.detail}</span>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="kb-main">
            <div className="kb-panel">
              <div className="kb-panelHead">
                <h3 className="kb-panelTitle">Kettlebell Work</h3>
                <span className="kb-chip" style={{ "--chip": "#4ECDC4" }}>
                  {day.work.length} Bloques
                </span>
              </div>

              <div className="kb-workList">
                {day.work.map((exercise) => (
                  <article className="kb-planCard" key={exercise.name}>
                    <div className="kb-planTop">
                      <span className="kb-chip" style={{ "--chip": tagColors[exercise.tag] || "#FCFAF8" }}>
                        {exercise.tag}
                      </span>
                      <div>
                        <h4 className="kb-planTitle">{exercise.name}</h4>
                        <p className="kb-planText">{exercise.detail}</p>
                      </div>
                      <div className="kb-check" aria-hidden="true" />
                    </div>
                  </article>
                ))}
              </div>
            </div>

            <aside className="kb-note">
              <h3 className="kb-noteTitle">Reglas del bloque</h3>
              <div className="kb-ruleList">
                <div className="kb-rule">Neutral lumbar siempre. Nunca conviertas el curl-up en crunch.</div>
                <div className="kb-rule">Si la tecnica cae, baja volumen antes de bajar atencion.</div>
                <div className="kb-rule">El dia de descanso sigue siendo parte del programa.</div>
              </div>
            </aside>
          </section>

          <section className="kb-main">
            <div className="kb-panel">
              <div className="kb-panelHead">
                <h3 className="kb-panelTitle">McGill Big 3</h3>
                <span className="kb-chip" style={{ "--chip": "#4ECDC4" }}>
                  Spine Prep
                </span>
              </div>

              <div className="kb-prepList">
                {day.mcgill.map((exercise) => (
                  <article className="kb-prepRow" key={exercise.name}>
                    <h4 className="kb-prepName">{exercise.name}</h4>
                    <div className="kb-pill">{exercise.sets}</div>
                    <div className="kb-pill is-accent">{exercise.reps}</div>
                    <p className="kb-prepNote">{exercise.note}</p>
                  </article>
                ))}
              </div>
            </div>

            <aside className="kb-note">
              <h3 className="kb-noteTitle">Protocolo McGill</h3>
              <p className="kb-noteText">
                Curl-up: espalda baja neutral, cero flexion lumbar. Side plank: linea recta de talon a hombro. Bird dog:
                pausa, control y pelvis quieta. La progresion de la segunda semana sale de la calidad, no del apuro.
              </p>
            </aside>
          </section>
        </div>
      </div>
    </>
  );
}
