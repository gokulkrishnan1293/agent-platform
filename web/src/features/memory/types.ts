// Memory items and feedback as the API returns them (memory-item.schema.json, docs/12-api.md#memory).
export type MemoryKind = 'episode' | 'correction' | 'lesson' | 'fact';
export type MemoryStatus = 'candidate' | 'active' | 'addressed' | 'retired' | 'expired';

export type MemoryItem = {
  id: string;
  scope: { kind: 'playground' | 'application'; agent: string; application_id?: string };
  kind: MemoryKind;
  status: MemoryStatus;
  text: string;
  body?: Record<string, unknown>;
  keys: Record<string, string | number | boolean>;
  signature?: string;
  case_key?: string;
  case_count?: number;
  helped: number;
  hurt: number;
  uses: number;
  provenance: {
    agent_version: string;
    run_ids?: string[];
    case_keys?: string[];
    feedback_ids?: string[];
    source_memory_ids?: string[];
    written_by?: string;
    author?: string;
  };
  flag?: string;
  created_at: string;
  updated_at: string;
  reviews?: { action: string; by: string; note: string | null; at: string }[];
};

export type Outcome = 'confirmed' | 'corrected' | 'extra' | 'missed';
export type FeedbackItem = {
  collection: string;
  item_id: string | null;
  outcome: Outcome;
  changed_fields: string[];
  final_value: Record<string, unknown> | null;
  credited: string[];
};
export type Feedback = {
  id: string;
  run_id: string;
  revision: number;
  status: 'queued' | 'processed' | 'superseded' | 'failed';
  error?: { message: string } | null;
  items: FeedbackItem[];
};
export type RunFeedback = { collections: Record<string, string>; feedback: Feedback | null };
