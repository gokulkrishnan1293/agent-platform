import { apiDelete, apiPost } from '../../lib/api';
export type Session = { id: string; started_at: string; agent: string };
export const start = (agent: string) => apiPost<Session>('/sessions', { agent });
export const end = (session: Session) => apiDelete('/sessions/' + session.id);
export const enqueue = (
  session: Session,
  version: string,
  memory_mode: string,
  input: unknown,
  case_key: string,
) =>
  apiPost<{ run_id: string }>('/runs', {
    agent: session.agent,
    session_id: session.id,
    mode: 'playground',
    version,
    memory_mode,
    input,
    ...(case_key ? { case_key } : {}),
  });
