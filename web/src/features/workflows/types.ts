// An application's draft, versions and publish check as the API returns them (docs/12-api.md).
import type { ApplicationDefinition } from '../../lib/contracts';
import type { Problem, Validation } from '../agents';

export type WorkflowDraft = {
  application: string;
  definition: ApplicationDefinition;
  definition_hash: string;
  updated_by: string;
  updated_at: string;
  validation: Validation;
};

export type WorkflowChanges = {
  live_version: string | null;
  proposed_version: string;
  same_as_live: boolean;
  breaking: string[];
  steps_added: string[];
  steps_removed: string[];
  agents: string[];
  tools_added: string[];
  tools_removed: string[];
  blocking: Problem[];
};

export type WorkflowVersion = {
  version: string;
  status: 'published' | 'deprecated';
  note: string | null;
  definition_hash: string;
  published_by: string;
  published_at: string;
  live: boolean;
};
export type WorkflowVersionDetail = WorkflowVersion & { definition: ApplicationDefinition };
export type PublishRequest = { version: string; note?: string; ungated: true; make_live: boolean };
