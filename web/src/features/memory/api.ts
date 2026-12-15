import { apiGet, apiPatch, apiPost } from '../../lib/api';
import type { Feedback, MemoryItem, RunFeedback } from './types';

/** A memory scope: an agent's playground, or that agent in one application (docs/06-memory.md#scopes). */
export type MemoryScope = { agent: string; application?: string };

const agentPath = (agent: string) => '/agents/' + encodeURIComponent(agent) + '/memory';
const scopePath = ({ agent, application }: MemoryScope) =>
  application
    ? '/applications/' + encodeURIComponent(application) + '/agents/' + encodeURIComponent(agent) + '/memory'
    : agentPath(agent);
const itemPath = (id: string) => '/memory/' + encodeURIComponent(id);

export type MemoryFilters = { kind?: string; status?: string; written_by?: string };
export const listMemory = (scope: MemoryScope, filters: MemoryFilters) => {
  const query = new URLSearchParams(Object.entries(filters).filter(([, v]) => v) as [string, string][]);
  return apiGet<MemoryItem[]>(scopePath(scope) + (query.size ? '?' + query.toString() : ''));
};
export const getMemory = (id: string) => apiGet<MemoryItem>(itemPath(id));
export type ReviewAction = 'approve' | 'retire' | 'address';
export const reviewMemory = (id: string, action: ReviewAction, note?: string) =>
  apiPost<MemoryItem>(itemPath(id) + '/' + action, note ? { note } : {});
export const editMemory = (id: string, text: string) => apiPatch<MemoryItem>(itemPath(id), { text });
export const writeMemory = (scope: MemoryScope, kind: 'lesson' | 'fact', text: string) =>
  apiPost<MemoryItem>('/memory', { ...scope, kind, text });
export const resetMemory = (agent: string) => apiPost<{ removed: number }>(agentPath(agent) + '/reset', {});

const runPath = (id: string) => '/runs/' + encodeURIComponent(id) + '/feedback';
export const runFeedback = (runId: string) => apiGet<RunFeedback>(runPath(runId));
export const sendFeedback = (runId: string, output: unknown) =>
  apiPost<{ feedback_id: string; revision: number }>(runPath(runId), { output });
export const getFeedback = (id: string) => apiGet<Feedback>('/feedback/' + encodeURIComponent(id));
