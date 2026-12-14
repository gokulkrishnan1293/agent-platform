import type { JsonSchema } from './agentDefinition';

type Schema = {
  type?: string | string[];
  properties?: Record<string, Schema>;
  required?: string[];
  items?: Schema;
  enum?: unknown[];
  default?: unknown;
  examples?: unknown[];
};

/** A placeholder value shaped like a JSON Schema: required properties only, one element per array. */
export function sampleValue(schema: JsonSchema, depth = 0): unknown {
  const s = schema as Schema;
  if (s.default !== undefined) return s.default;
  if (s.examples?.length) return s.examples[0];
  if (s.enum?.length) return s.enum[0];
  const type = Array.isArray(s.type) ? s.type.find((t) => t !== 'null') : s.type;
  if (depth > 6) return null;
  switch (type) {
    case 'object': {
      const keys = s.required ?? Object.keys(s.properties ?? {});
      const props = s.properties ?? {};
      return Object.fromEntries(keys.map((k) => [k, sampleValue((props[k] ?? {}) as JsonSchema, depth + 1)]));
    }
    case 'array':
      return s.items ? [sampleValue(s.items as JsonSchema, depth + 1)] : [];
    case 'integer':
    case 'number':
      return 1;
    case 'boolean':
      return false;
    case 'string':
      return '…';
    default:
      return null;
  }
}
