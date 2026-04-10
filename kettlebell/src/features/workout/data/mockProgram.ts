export type WorkoutBlockTag = 'FINISHER' | 'HEAVY' | 'MAIN' | 'MOBILITY' | 'RECOVERY';

export type PrepExercise = {
  name: string;
  note: string;
  reps: string;
  sets: string;
};

export type WorkoutBlock = {
  detail: string;
  name: string;
  tag: WorkoutBlockTag;
};

export type WorkoutDay = {
  color: string;
  day: string;
  focus: string;
  label: string;
  mood: string;
  prep: Array<PrepExercise>;
  work: Array<WorkoutBlock>;
};

export const workoutWeek: Array<WorkoutDay> = [
  {
    day: 'Day 1',
    label: 'Push + Balistico',
    focus: 'Anti-extension / Push Full',
    mood: 'Densidad metabolica',
    color: 'var(--yellow)',
    prep: [
      { name: 'McGill Curl-up', sets: '2', reps: '6', note: 'Lumbar pegada al suelo.' },
      { name: 'Side Plank', sets: '1/lado', reps: '15s', note: 'Linea recta, cadera alta.' },
      { name: 'Bird Dog', sets: '1', reps: '6/lado', note: 'Pausa 2s, sin rotacion.' },
    ],
    work: [
      {
        name: 'Complejo A1',
        detail: 'Clean → Front Squat → Press (2KB). 5x5 sin soltar. 90s rest.',
        tag: 'HEAVY',
      },
      {
        name: 'Bloque A2',
        detail: 'Chinups ↔ Dips ↔ Hollow Hold. 4 rondas. Max reps (hold 30-45s).',
        tag: 'MAIN',
      },
      {
        name: 'MetCon A3',
        detail: 'Swing + Burpee escalera paralela 10→1. Sin descanso.',
        tag: 'FINISHER',
      },
    ],
  },
  {
    day: 'Day 2',
    label: 'Pull + Hinge',
    focus: 'Core rotacional / Pull Full',
    mood: 'Fuerza unilateral',
    color: 'var(--orange)',
    prep: [
      { name: 'McGill Curl-up', sets: '2', reps: '6', note: 'Dosis minima efectiva.' },
      { name: 'Side Plank', sets: '1/lado', reps: '15s', note: 'Codo bajo el hombro.' },
      { name: 'Bird Dog', sets: '1', reps: '6/lado', note: 'Control, no velocidad.' },
    ],
    work: [
      {
        name: 'Complejo B1',
        detail: 'Half Snatch → Row → RDL (2KB). 5x5 sin soltar. 90s rest.',
        tag: 'HEAVY',
      },
      {
        name: 'Bloque B2',
        detail: 'Ab Wheel ↔ Windmill. 4 rondas. Max reps (alternar lados).',
        tag: 'MAIN',
      },
      {
        name: 'MetCon B3',
        detail: 'Goblet Squat + Burpee escalera paralela 10→1. Sin descanso.',
        tag: 'FINISHER',
      },
    ],
  },
  {
    day: 'Day 3',
    label: 'Reset',
    focus: 'Recuperacion activa',
    mood: 'Bajar revoluciones',
    color: 'var(--cyan)',
    prep: [
      { name: 'McGill Curl-up', sets: '2', reps: '6', note: 'Solo activacion.' },
      { name: 'Side Plank', sets: '1/lado', reps: '20s', note: 'Respiracion nasal.' },
      { name: 'Bird Dog', sets: '1', reps: '6/lado', note: 'Movimiento lento.' },
    ],
    work: [
      { name: 'Walk', detail: '20-30 min paso moderado, respiracion nasal.', tag: 'MOBILITY' },
      { name: 'Hip Flow', detail: '5 min: 90/90, psoas, piriforme.', tag: 'MOBILITY' },
      { name: 'Soft Tissue', detail: 'Foam roll toracica y pantorrillas.', tag: 'RECOVERY' },
    ],
  },
];

export const tagTones: Record<WorkoutBlockTag, string> = {
  HEAVY: 'var(--orange)',
  MAIN: 'var(--yellow)',
  FINISHER: 'var(--pink)',
  MOBILITY: 'var(--cyan)',
  RECOVERY: 'var(--violet)',
};
