import sessionsData from '@/data/sessions.json';

export interface Session {
  session: {
    session_id: string;
    session_date_raw: string;
    session_type_raw: string;
    session_comparable_volume_kg: number | null;
    session_density_kg_per_min: number | null;
    peak_external_load_kg: number | null;
    reddit_url: string;
    scraped_at: string;
  };
  blocks: Array<{
    block_id: string;
    block_label_raw: string;
    block_type: string;
    comparable_volume_load_kg: number;
    system_volume_load_kg: number | null;
    density_load_kg_per_min: number | null;
  }>;
  exercises: Array<{
    detail_id: string;
    exercise_name_raw: string;
    exercise_name_canonical: string;
    movement_pattern: string;
    role_in_session: string;
    implement_type: string;
    external_load_per_rep_kg: number | null;
    total_reps_num: number | null;
    volume_load_external_kg: number | null;
    volume_load_system_kg: number | null;
    include_in_volume_calc: number;
  }>;
}

export interface SessionsData {
  sessions: Array<Session>;
  lastUpdated: string | null;
  source: string;
}

export function useSessions() {
  const data = sessionsData as SessionsData;

  return {
    sessions: data.sessions || new Array<Session>(),
    lastUpdated: data.lastUpdated,
    source: data.source,
    isEmpty: !data.sessions?.length,
  };
}

export function getSessionVolume(session: Session): number {
  return session.session.session_comparable_volume_kg ?? 0;
}

export function getSessionExercises(session: Session, movementPattern?: string) {
  if (movementPattern) {
    return session.exercises.filter((e) => e.movement_pattern === movementPattern);
  }
  return session.exercises;
}

export function getTotalReps(session: Session): number {
  return session.exercises.reduce((sum, e) => sum + (e.total_reps_num ?? 0), 0);
}
