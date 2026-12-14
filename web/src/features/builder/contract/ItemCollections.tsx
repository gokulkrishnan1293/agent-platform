import type { JsonSchema } from '../../../lib/contracts';

type Collection = { path: string; label?: string; match?: string[]; compare?: Record<string, unknown> };

/** The arrays the output tracks item by item (`x-item-collections`); edited in the output schema. */
export function ItemCollections({ schema }: { schema: JsonSchema }) {
  const collections = (schema['x-item-collections'] ?? {}) as Record<string, Collection>;
  const entries = Object.entries(collections);
  return (
    <section className="flex flex-col gap-1">
      <h4 className="text-xs font-medium tracking-wide text-muted uppercase">Item collections</h4>
      {entries.length === 0 ? (
        <p className="text-xs text-muted">
          None. Add{' '}
          <code className="font-mono">
            "x-item-collections": {'{ "name": { "path": "…", "label": "…", "match": ["…"] } }'}
          </code>{' '}
          to track items for feedback and evals. <code className="font-mono">match</code> pairs an item with
          its corrected counterpart (default: the label); <code className="font-mono">compare</code> names the
          fields that count (default: all others).
        </p>
      ) : (
        <ul className="flex flex-col gap-1">
          {entries.map(([name, c]) => (
            <li key={name} className="font-mono text-xs">
              {name}: <span className="text-muted">path</span> {c.path}
              {c.label && (
                <>
                  {' '}
                  <span className="text-muted">label</span> {c.label}
                </>
              )}{' '}
              <span className="text-muted">match</span>{' '}
              {(c.match ?? (c.label ? [c.label] : ['whole item'])).join(', ')}
              {c.compare && (
                <>
                  {' '}
                  <span className="text-muted">compare</span> {Object.keys(c.compare).join(', ')}
                </>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
