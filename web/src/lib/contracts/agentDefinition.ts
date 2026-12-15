// The agent definition as stored in a draft or version (docs/contracts/agent-definition.schema.json).
export type JsonSchema = Record<string, unknown>;

export type ToolRef = { name: string; version: string };
export type SkillRef = { name: string; version: number | 'draft' };

export type Reasoning = { effort?: 'low' | 'medium' | 'high'; budget_tokens?: number };

export type ModelSettings = {
  name?: string;
  temperature?: number;
  max_tokens?: number;
  /** null on a step turns off the agent's reasoning. */
  reasoning?: Reasoning | null;
  params?: Record<string, unknown>;
};

export type StepLimits = {
  max_turns?: number;
  max_tool_calls?: number;
  max_tokens?: number;
  max_invalid_outputs?: number;
  timeout_s?: number;
};

type StepBase = {
  id: string;
  description?: string;
  inputs?: Record<string, unknown>;
  for_each?: string;
  max_concurrency?: number;
  on_item_error?: 'fail' | 'skip';
};

export type ToolStep = StepBase & { type: 'tool'; tool: ToolRef };

export type AgentStep = StepBase & {
  type: 'agent';
  skill: SkillRef;
  tools?: ToolRef[];
  output_schema: JsonSchema;
  model?: ModelSettings;
  limits?: StepLimits;
  receive_memory?: boolean;
};

export type Step = ToolStep | AgentStep;

/** The memory tools an agent step may be offered (docs/06-memory.md#memory-tools-during-a-task). */
export type RecallTool = {
  enabled?: boolean;
  max_calls?: number;
  max_items?: number;
  include_candidates?: boolean;
};
export type RememberTool = {
  enabled?: boolean;
  max_writes?: number;
  similarity?: number;
  activate_after?: number;
};

export type MemoryPolicy = {
  keys?: Record<string, string>;
  search_from?: string[];
  max_items?: number;
  write_episodes?: boolean;
  promote_after?: number;
  demote_margin?: number;
  auto_activate?: boolean;
  recall_tool?: RecallTool;
  remember_tool?: RememberTool;
};

export type AgentDefinition = {
  name: string;
  version: string;
  description?: string;
  input_schema: JsonSchema;
  output_schema: JsonSchema;
  model: ModelSettings;
  steps: Step[];
  output?: string;
  memory?: MemoryPolicy;
  limits?: { max_tokens?: number; timeout_s?: number };
  eval_gate?: Record<string, unknown>;
};
