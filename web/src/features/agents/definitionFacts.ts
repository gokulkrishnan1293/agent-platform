import type { AgentDefinition } from '../../lib/contracts';

/** Every tool the agent uses, as `name@version`: tool steps' tools and agent steps' allowed tools. */
export function stepTools(definition: AgentDefinition): string[] {
  const found = new Set<string>();
  for (const step of definition.steps) {
    const refs = step.type === 'tool' ? [step.tool] : (step.tools ?? []);
    refs.forEach((ref) => found.add(`${ref.name}@${ref.version}`));
  }
  return [...found].sort();
}

/** Skill names the agent's steps use, in step order. */
export function stepSkills(definition: AgentDefinition): string[] {
  const names = definition.steps.flatMap((step) => (step.type === 'agent' ? [step.skill.name] : []));
  return [...new Set(names)];
}
