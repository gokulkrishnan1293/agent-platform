/** The `data` of a run event, as the trace views read it (docs/contracts/run-event.schema.json). */
export type Data = {
  type?: string;
  tool?: string;
  model?: string;
  status?: string;
  message?: string;
  decision_summary?: string;
  turn?: number;
  reasoning_tokens?: number;
  reasoning_summary?: string;
  reasoning?: string;
  reasoning_redacted?: boolean;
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
