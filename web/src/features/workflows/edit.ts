import type { ApplicationDefinition, WorkflowStep } from '../../lib/contracts';
import { waitsFor } from './order';

type Def = ApplicationDefinition;

/** A step id from a name: lowercase, underscores, unique in the workflow. */
export function freshId(definition: Def, base: string): string {
  const stem =
    base
      .toLowerCase()
      .replace(/[^a-z0-9_]+/g, '_')
      .replace(/^_+|_+$/g, '') || 'step';
  const taken = new Set(definition.steps.map((s) => s.id));
  let id = stem;
  for (let n = 2; taken.has(id); n += 1) id = `${stem}_${n}`;
  return id;
}

function append(definition: Def, step: WorkflowStep): [Def, string] {
  return [{ ...definition, steps: [...definition.steps, step] }, step.id];
}

export const addAgentStep = (definition: Def, name: string, version: string) =>
  append(definition, {
    id: freshId(definition, name.split('.').pop() ?? name),
    type: 'agent',
    agent: { name, version },
    inputs: {},
  });

export const addToolStep = (definition: Def, name: string, version: string) =>
  append(definition, { id: freshId(definition, name), type: 'tool', tool: { name, version }, inputs: {} });

/** Removes a step, and makes what waited for it wait for what it waited for. */
export function removeStep(definition: Def, id: string): Def {
  const waits = waitsFor(definition.steps);
  const inherited = waits[id] ?? [];
  const steps = definition.steps
    .filter((s) => s.id !== id)
    .map((s) => {
      const mine = waits[s.id] ?? [];
      if (!mine.includes(id)) return s.after === undefined ? { ...s, after: mine } : s;
      return { ...s, after: [...new Set([...mine.filter((w) => w !== id), ...inherited])] };
    });
  return { ...definition, steps };
}

export function updateStep(definition: Def, id: string, change: (step: WorkflowStep) => WorkflowStep): Def {
  return { ...definition, steps: definition.steps.map((s) => (s.id === id ? change(s) : s)) };
}

/** Sets what a step waits for. */
export const setAfter = (definition: Def, id: string, after: string[]) =>
  updateStep(definition, id, (s) => ({ ...s, after }));

export function connect(definition: Def, source: string, target: string): Def {
  const order = definition.steps.map((s) => s.id);
  if (order.indexOf(source) >= order.indexOf(target)) return definition;
  const current = waitsFor(definition.steps)[target] ?? [];
  return setAfter(definition, target, [...new Set([...current, source])]);
}

export function disconnect(definition: Def, source: string, target: string): Def {
  const current = waitsFor(definition.steps)[target] ?? [];
  return setAfter(
    definition,
    target,
    current.filter((w) => w !== source),
  );
}

/** Renames a step and every `after`, reference and output that points at it. */
export function renameStep(definition: Def, from: string, to: string): Def {
  const ref = (value: unknown): unknown =>
    typeof value === 'string' && (value === `$steps.${from}` || value.startsWith(`$steps.${from}.`))
      ? `$steps.${to}` + value.slice(`$steps.${from}`.length)
      : value;
  const steps = definition.steps.map((s) => ({
    ...s,
    id: s.id === from ? to : s.id,
    after: s.after?.map((a) => (a === from ? to : a)),
    for_each: ref(s.for_each) as string | undefined,
    inputs: Object.fromEntries(Object.entries(s.inputs ?? {}).map(([k, v]) => [k, ref(v)])),
  }));
  const output =
    typeof definition.output === 'object'
      ? Object.fromEntries(Object.entries(definition.output).map(([k, v]) => [k, ref(v) as string]))
      : (ref(definition.output) as string | undefined);
  return { ...definition, steps, output };
}
