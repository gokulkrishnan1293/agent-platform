// Reading and replacing the array at a collection's dot path, and keeping a field's JSON type when edited.

export function itemsAt(value: unknown, path: string): Record<string, unknown>[] {
  let node: unknown = value;
  for (const key of path.split('.')) {
    node = node && typeof node === 'object' ? (node as Record<string, unknown>)[key] : undefined;
  }
  return Array.isArray(node) ? (node as Record<string, unknown>[]) : [];
}

export function withItems(value: unknown, path: string, items: unknown[]): unknown {
  const [key, ...rest] = path.split('.');
  const base = value && typeof value === 'object' ? (value as Record<string, unknown>) : {};
  if (key === undefined) return value;
  return { ...base, [key]: rest.length ? withItems(base[key], rest.join('.'), items) : items };
}

/** Text typed into a field, as the type the field had: numbers stay numbers, booleans stay booleans. */
export function coerce(previous: unknown, text: string): unknown {
  if (typeof previous === 'number' && text.trim() !== '' && !Number.isNaN(Number(text))) return Number(text);
  if (typeof previous === 'boolean') return text === 'true';
  if (previous !== null && typeof previous === 'object') {
    try {
      return JSON.parse(text) as unknown;
    } catch {
      return previous;
    }
  }
  return text;
}

export const shown = (value: unknown) =>
  typeof value === 'string' ? value : value === undefined ? '' : JSON.stringify(value);
