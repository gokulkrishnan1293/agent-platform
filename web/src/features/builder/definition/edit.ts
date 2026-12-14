import type { AgentDefinition, AgentStep, Step, ToolStep } from '../../../lib/contracts';

/** `base`, or `base_2`, `base_3`… so step ids stay unique. */
export function uniqueId(definition: AgentDefinition, base: string): string {
  const taken = new Set(definition.steps.map((step) => step.id));
  const clean =
    base
      .toLowerCase()
      .replace(/[^a-z0-9_]/g, '_')
      .replace(/^[^a-z]+/, '') || 'step';
  if (!taken.has(clean)) return clean;
  let n = 2;
  while (taken.has(`${clean}_${n}`)) n += 1;
  return `${clean}_${n}`;
}

/** Append a tool step on the tool's major version; returns the definition and the new step id. */
export function addToolStep(
  definition: AgentDefinition,
  name: string,
  version: string,
): [AgentDefinition, string] {
  const id = uniqueId(definition, name);
  const step: ToolStep = {
    id,
    type: 'tool',
    tool: { name, version: version.split('.')[0] ?? version },
    inputs: {},
  };
  return [{ ...definition, steps: [...definition.steps, step] }, id];
}

/** Append an agent step; its skill is chosen in the inspector. */
export function addAgentStep(definition: AgentDefinition, skill = ''): [AgentDefinition, string] {
  const id = uniqueId(definition, 'agent_step');
  const step: AgentStep = {
    id,
    type: 'agent',
    skill: { name: skill, version: 'draft' },
    output_schema: { type: 'object', properties: {} },
    inputs: {},
  };
  return [{ ...definition, steps: [...definition.steps, step] }, id];
}

export function removeStep(definition: AgentDefinition, id: string): AgentDefinition {
  return { ...definition, steps: definition.steps.filter((step) => step.id !== id) };
}

/** Move a step earlier (-1) or later (+1); steps never leave the list. */
export function moveStep(definition: AgentDefinition, id: string, delta: -1 | 1): AgentDefinition {
  const steps = [...definition.steps];
  const from = steps.findIndex((step) => step.id === id);
  const to = from + delta;
  if (from < 0 || to < 0 || to >= steps.length) return definition;
  const [moved] = steps.splice(from, 1);
  if (moved) steps.splice(to, 0, moved);
  return { ...definition, steps };
}

export function updateStep(
  definition: AgentDefinition,
  id: string,
  change: (step: Step) => Step,
): AgentDefinition {
  return { ...definition, steps: definition.steps.map((step) => (step.id === id ? change(step) : step)) };
}

/** Set one field of a step; `undefined` removes it. */
export function setStepField(step: Step, key: string, value: unknown): Step {
  const rest = Object.entries(step).filter(([name]) => name !== key);
  const keep = value === undefined || value === '' ? [] : [[key, value]];
  return Object.fromEntries([...rest, ...keep]) as Step;
}

/** Set or remove one input of a step. */
export function setInput(step: Step, name: string, value: unknown): Step {
  const rest = Object.entries(step.inputs ?? {}).filter(([key]) => key !== name);
  return { ...step, inputs: Object.fromEntries(value === undefined ? rest : [...rest, [name, value]]) };
}
