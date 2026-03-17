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
  prep: PrepExercise[];
  work: WorkoutBlock[];
};

export const workoutWeek: WorkoutDay[] = [
  {
    day: 'Day 1',
    label: 'Workout A',
    focus: 'Torso / Estabilidad',
    mood: 'Entrada fuerte',
    color: 'var(--yellow)',
    prep: [
      { name: 'McGill Curl-up', sets: '3', reps: '8/6/4', note: 'Espalda baja neutral.' },
      {
        name: 'Side Plank',
        sets: '3/lado',
        reps: '10s hold',
        note: 'Sube solo si no colapsa la linea.',
      },
      { name: 'Bird Dog', sets: '3', reps: '8/lado', note: 'Pausa 2s en extension.' },
    ],
    work: [
      {
        name: 'Everest Complex',
        detail: '3 sets - DL, Clean, Squat, Jerk, OH Squat x4 ciclos.',
        tag: 'HEAVY',
      },
      {
        name: 'DBL Snatch to TGU',
        detail: '20 min clock - 3 snatches y 1 TGU por lado.',
        tag: 'MAIN',
      },
      {
        name: 'Inverse Ladders',
        detail: 'Pushup + renegade row de 6 a 1 y de 1 a 6.',
        tag: 'FINISHER',
      },
    ],
  },
  {
    day: 'Day 2',
    label: 'Workout B',
    focus: 'Cadera / Pull / Long Cycle',
    mood: 'Volumen tecnico',
    color: 'var(--orange)',
    prep: [
      {
        name: 'McGill Curl-up',
        sets: '3',
        reps: '8/6/4',
        note: 'Mantener neutro antes del trabajo pesado.',
      },
      { name: 'Side Plank', sets: '3/lado', reps: '15s hold', note: 'Codo debajo del hombro.' },
      { name: 'Bird Dog', sets: '3', reps: '8/lado', note: 'Sin rotacion pelvica.' },
    ],
    work: [
      { name: 'Outside Legs Swings', detail: '4x6-8 con carga alta y ritmo limpio.', tag: 'HEAVY' },
      { name: 'DBL Long Cycle EMOM', detail: '20 min, 4-5 reps por minuto.', tag: 'MAIN' },
      {
        name: 'Leg Lava Complex',
        detail: '2 rounds de bloque interno con squat y RDL.',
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
      { name: 'McGill Curl-up', sets: '2', reps: '6/4/2', note: 'Dosis minima efectiva.' },
      {
        name: 'Side Plank',
        sets: '2/lado',
        reps: '20s hold',
        note: 'Respiracion suave y linea estable.',
      },
      { name: 'Bird Dog', sets: '2', reps: '6/lado', note: 'Mejorar calidad, no fatigar.' },
    ],
    work: [
      { name: 'Walk', detail: '20-30 min a paso moderado con respiracion nasal.', tag: 'MOBILITY' },
      { name: 'Hip Flow', detail: '5 min con 90/90, psoas y piriforme.', tag: 'MOBILITY' },
      {
        name: 'Soft Tissue',
        detail: 'Foam roll suave para toracica y pantorrillas.',
        tag: 'RECOVERY',
      },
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
