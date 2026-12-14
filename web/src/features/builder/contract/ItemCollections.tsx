import type { JsonSchema } from '../../../lib/contracts';

type Collection = { path: string; label?: string };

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
            "x-item-collections": {'{ "name": { "path": "…", "label": "…" } }'}
          </code>{' '}
          to track items for feedback and evals.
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
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
