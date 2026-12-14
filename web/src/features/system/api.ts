import { apiGet } from '../../lib/api';

export type DatabaseStatus = {
  ok: boolean;
  server_version: string | null;
  pgvector_version: string | null;
  migration: string | null;
  error: string | null;
};

export type Health = { status: 'ok' | 'degraded'; database: DatabaseStatus };

/** GET /health. A 503 still carries the body, saying what is wrong. */
export const getHealth = () => apiGet<Health>('/health', { acceptStatus: [503] });
