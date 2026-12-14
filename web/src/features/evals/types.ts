// Shapes of the evaluation API (docs/12-api.md#evaluation).
export type Json = Record<string, unknown>;

export type EvalSet = {
  id: string;
  agent: string;
  name: string;
  description: string | null;
  scoring: Json;
  cases: number;
  created_at: string;
};

export type EvalCase = {
  id: string;
  revision: number;
  eval_set: string;
  input: Json;
  expected: Json;
  tags: string[];
  source: 'manual' | 'upload' | 'playground' | 'feedback';
  source_ref: string | null;
  created_at: string;
};

export type DiffEntry = {
  path: string;
  kind: 'missed' | 'extra' | 'changed' | 'failed';
  expected?: unknown;
  actual?: unknown;
  reason: string;
};

export type EvalSummary = {
  cases: number;
  metrics: Record<string, number>;
  pass_rate: number;
  failures: number;
  tokens: number;
  tool_calls: number;
  duration_ms: number;
};

export type CaseResult = {
  case_id: string;
  case_revision: number;
  tags: string[];
  run_id: string;
  run_status: string;
  score: number | null;
  passed: boolean | null;
  metrics: Record<string, number> | null;
  diff: DiffEntry[] | null;
  usage: { tokens_in?: number; tokens_out?: number; duration_ms?: number } | null;
};

export type EvalRun = {
  id: string;
  eval_set: string;
  eval_set_id: string;
  agent: string;
  agent_version: string;
  definition_hash: string;
  memory_mode: string;
  status: 'running' | 'succeeded' | 'failed';
  summary: EvalSummary | null;
  progress: { cases: number; scored: number };
  started_at: string;
  ended_at: string | null;
  results?: CaseResult[];
};

export type ComparedCase = {
  case_id: string;
  a: CaseResult;
  b: CaseResult;
  delta: number;
  flipped: 'fixed' | 'broke' | null;
  usage_delta: { tokens: number; duration_ms: number };
};

export type Comparison = { a: EvalRun; b: EvalRun; metrics: string[]; cases: ComparedCase[] };

export type GateRow = {
  metric: string;
  value: number | null;
  minimum: number | null;
  baseline: number | null;
  passed: boolean;
};

export type GateCheck = {
  configured: boolean;
  passed: boolean;
  reason: string;
  eval_set?: string;
  eval_set_id?: string;
  eval_run_id?: string;
  baseline_version?: string | null;
  rows: GateRow[];
};
