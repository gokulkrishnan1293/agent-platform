// Applications as the API returns them (docs/09-applications.md, feedback.schema.json#/$defs/policy).
export type Comparator = string | { comparator: string; [option: string]: unknown };
export type FeedbackPolicy = {
  key: 'case_key';
  window_days?: number;
  mapper?: { name: string; version: string };
  partial?: boolean;
  collections: Record<
    string,
    { match: string[]; compare?: Record<string, Comparator>; producer_step?: string }
  >;
};

export type LinkedAgent = {
  agent: string;
  pinned_version: string;
  version_status: 'published' | 'deprecated';
  memory_mode: 'on' | 'off';
  feedback_policy: FeedbackPolicy | null;
  linked_at: string;
  updated_at: string;
  /** Candidate lessons waiting in this application's memory of the agent. */
  to_review: number;
};

export type Application = {
  id: string;
  name: string;
  description: string | null;
  status: 'active' | 'paused';
  created_at: string;
  /** The links, which follow the live version. */
  agents: LinkedAgent[];
  live_version: string | null;
  draft: DraftSummary | null;
};

export type DraftSummary = {
  updated_at: string;
  errors: number;
  steps: number;
  /** The draft differs from the live version (or nothing is live yet). */
  unpublished_changes: boolean;
};

export type FeedbackRow = {
  id: string;
  agent: string;
  run_id: string;
  case_key: string;
  revision: number;
  status: 'queued' | 'processed' | 'superseded' | 'failed';
  source: string | null;
  received_at: string;
  processed_at: string | null;
  outcomes: Partial<Record<'confirmed' | 'corrected' | 'extra' | 'missed', number>>;
  error?: { message: string };
};
export type AwaitingCase = {
  agent: string;
  run_id: string;
  case_key: string | null;
  ended_at: string;
  review_due_at: string | null;
};
export type ApplicationFeedback = { feedback: FeedbackRow[]; awaiting: AwaitingCase[] };
