import type { AgentDefinition } from '../../lib/contracts';

export type AgentSummary = {
  name: string;
  description: string;
  owner: string;
  created_at: string;
  latest_version: string | null;
  versions: number;
  draft_updated_at: string | null;
  draft_errors: number;
  steps: number;
  /** Candidate memory items waiting for a reviewer. */
  to_review?: number;
  activity?: { runs?: number; tokens?: number; cost?: number; items?: number; p50_ms?: number };
};

export type VersionSummary = {
  version: string;
  status: 'published' | 'deprecated';
  note: string | null;
  definition_hash: string;
  published_by: string;
  published_at: string;
};

export type PinnedBy = { name: string; version: string; memory_mode: 'on' | 'off' };

export type AgentDetail = AgentSummary & {
  step_counts?: Record<string, number>;
  published: VersionSummary[];
  /** Applications linking the agent, with the version each pins. */
  applications?: PinnedBy[];
};
export type AgentVersion = VersionSummary & { definition: AgentDefinition };

export type Problem = {
  severity: 'error' | 'warning';
  code: string;
  message: string;
  step: string | null;
  field: string | null;
};
export type RefOption = { ref: string; type: string | null };
export type Validation = {
  problems: Problem[];
  references: Record<string, RefOption[]>;
  outputs: RefOption[];
};

export type Draft = {
  agent: string;
  definition: AgentDefinition;
  definition_hash: string;
  updated_by: string;
  updated_at: string;
  validation: Validation;
};

export type PublishChanges = {
  base_version: string | null;
  proposed_version: string;
  breaking: string[];
  steps_added: string[];
  steps_removed: string[];
  skills: string[];
  tools_added: string[];
  tools_removed: string[];
  model: string | null;
  blocking: Problem[];
  model_check: string;
  /** The draft's gate check; see features/evals GateCheck. */
  gate: { configured: boolean; passed: boolean; reason: string; rows: unknown[] };
};

export type ModelList = { available: boolean; models: string[]; reason: string | null };
export type SchemaCheck = {
  schema_valid: boolean;
  valid: boolean;
  issues: { path: string; message: string }[];
};
