import type { AgentDefinition } from '../../../lib/contracts';
import type { FeedbackPolicy } from '../../applications/types';

type Collection = { label?: string; match?: string[]; compare?: Record<string, unknown> };

/** A starting policy from the version's item collections: their agent-level match and compare, a 30-day window. */
export function policyTemplate(definition?: AgentDefinition): FeedbackPolicy {
  const collections = (definition?.output_schema['x-item-collections'] ?? {}) as Record<string, Collection>;
  const steps = definition?.steps ?? [];
  const last = steps[steps.length - 1]?.id;
  return {
    key: 'case_key',
    window_days: 30,
    partial: false,
    collections: Object.fromEntries(
      Object.entries(collections).map(([name, c]) => [
        name,
        {
          match: c.match ?? (c.label ? [c.label] : ['id']),
          ...(c.compare ? { compare: c.compare as Record<string, string> } : {}),
          ...(last ? { producer_step: last } : {}),
        },
      ]),
    ),
  };
}
