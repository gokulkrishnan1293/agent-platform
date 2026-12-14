// An application version's workflow (docs/contracts/application-definition.schema.json).
import type { JsonSchema, ToolRef } from './agentDefinition';

type WorkflowStepBase = {
  id: string;
  description?: string;
  /** Omitted: wait for the previous step. []: start with the run. Several: wait for all of them. */
  after?: string[];
  inputs?: Record<string, unknown>;
  for_each?: string;
  max_concurrency?: number;
  on_item_error?: 'fail' | 'skip';
};

export type WorkflowAgentStep = WorkflowStepBase & {
  type: 'agent';
  agent: { name: string; version: string };
  memory_mode?: 'on' | 'off';
  feedback_policy?: Record<string, unknown> | null;
};
export type WorkflowToolStep = WorkflowStepBase & { type: 'tool'; tool: ToolRef };
export type WorkflowStep = WorkflowAgentStep | WorkflowToolStep;

export type ApplicationDefinition = {
  name: string;
  version: string;
  description?: string;
  input_schema: JsonSchema;
  output_schema: JsonSchema;
  steps: WorkflowStep[];
  /** One reference, or an object of references; omitted: the last step's output. */
  output?: string | Record<string, string>;
  limits?: { timeout_s?: number };
};
