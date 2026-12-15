import { apiGet, apiPost } from '../../lib/api';
export type Run = {
  id: string;
  agent?: string;
  agent_version?: string;
  tool?: { name: string; version: string };
  mode: string;
  status: string;
  memory_mode: string;
  queued_at: string;
  session_id?: string;
  application_id?: string;
  case_key?: string;
  /** Workflow runs and their child runs: the application version that ran. */
  application_version?: string;
  parent_run_id?: string;
  parent_step_id?: string;
  item_index?: number;
  children?: RunChild[];
  input?: unknown;
  output?: unknown;
  error?: { message: string };
  usage?: {
    duration_ms: number;
    tokens_in: number;
    tokens_out: number;
    tool_calls: number;
    model_calls: number;
    cost_usd?: number;
  };
  items?: {
    item_id: string;
    collection: string;
    index: number;
    producer_step: string;
    item_index?: number;
    memory_used?: string[];
  }[];
};
export type RunChild = {
  step_id: string;
  item_index: number | null;
  run_id: string;
  agent: string;
  status: string;
};
export type Data = {
  type?: string;
  tool?: string;
  model?: string;
  status?: string;
  message?: string;
  decision_summary?: string;
  context?: Record<string, number>;
  skill?: { name: string; version: number | string };
  tokens_in?: number;
  tokens_out?: number;
  args?: Record<string, unknown>;
  result_summary?: string;
  scope?: string;
  items?: { memory_id: string; kind?: string; rank?: number; score?: number }[];
  source?: string;
  query?: string;
  text?: string;
  result?: 'saved' | 'supported' | 'already_known' | 'rejected';
  reason?: string;
  matched_by?: string;
  similarity?: number;
};
export type TraceEvent = {
  id: string;
  run_id: string;
  seq: number;
  parent_id?: string;
  kind: string;
  ts: string;
  step_id?: string;
  item_index?: number;
  duration_ms?: number;
  data: Data;
  blob?: unknown;
};
export type View = { status?: string; events: TraceEvent[]; selected: number; select: (n: number) => void };
export const runPath = (id: string) => '/runs/' + encodeURIComponent(id);
export const getRun = (id: string) => apiGet<Run>(runPath(id));
export const cancelRun = (id: string) => apiPost(runPath(id) + '/cancel', {});
export const listRuns = (filters: string) => apiGet<Run[]>('/runs?' + filters);
export const payload = (event: TraceEvent) =>
  apiGet<Data>(runPath(event.run_id) + '/events/' + event.id + '/payload');
export const live = (run: Run) => ['queued', 'running'].includes(run.status);
export const title = (e: TraceEvent) =>
  e.data.tool ?? e.data.model ?? e.data.message ?? e.kind.replaceAll('_', ' ');
export const duration = (ms?: number) =>
  ms === undefined ? '—' : ms < 1000 ? ms + ' ms' : (ms / 1000).toFixed(1) + ' s';
export const colors: Record<string, string> = {
  model_call: 'border-event-model bg-accent-soft text-accent-ink',
  tool_call: 'border-event-tool bg-link-soft text-link-ink',
  error: 'border-event-error bg-danger-soft text-danger',
  validation: 'border-event-evidence bg-warn-soft text-warn-ink',
};
