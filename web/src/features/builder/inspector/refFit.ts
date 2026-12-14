import type { JsonSchema } from '../../../lib/contracts';

/** JSON types a schema allows, or null when it doesn't say (then anything fits). */
export function schemaTypes(schema: JsonSchema | undefined): Set<string> | null {
  if (!schema) return null;
  const options = (schema.anyOf ?? schema.oneOf) as JsonSchema[] | undefined;
  if (Array.isArray(options)) {
    const all = options.map(schemaTypes);
    return all.some((t) => t === null) ? null : new Set(all.flatMap((t) => [...(t ?? [])]));
  }
  const declared = schema.type;
  if (typeof declared === 'string') return new Set([declared]);
  if (Array.isArray(declared)) return new Set(declared as string[]);
  if (schema.properties) return new Set(['object']);
  if (schema.items) return new Set(['array']);
  return null;
}

/** The types in a server type label such as `array<object>|null`. */
export function labelTypes(label: string | null): Set<string> | null {
  if (!label) return null;
  return new Set(label.split('|').map((part) => part.replace(/<.*$/, '')));
}

/** Whether a reference of type `label` may go where `target` types are accepted. Null is not checked. */
export function fits(label: string | null, target: Set<string> | null): boolean {
  const have = labelTypes(label);
  if (!have || !target) return true;
  const accepted = new Set(target);
  if (accepted.has('number')) accepted.add('integer');
  const present = [...have].filter((t) => t !== 'null');
  return present.length === 0 || present.every((t) => accepted.has(t));
}
