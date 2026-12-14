import { Plus, Trash2 } from 'lucide-react';
import { Button, INPUT_CLASS } from '../../../ui';
import { coerce, shown } from './paths';

type Item = Record<string, unknown>;
type Props = { name: string; items: Item[]; onChange: (items: Item[]) => void };

/** One item collection as rows: edit a field, remove an item, add one shaped like the first. */
export function CollectionEditor({ name, items, onChange }: Props) {
  const fields = [...new Set(items.flatMap((item) => Object.keys(item)))].filter((f) => f !== 'memory_used');
  const update = (index: number, field: string, text: string) =>
    onChange(items.map((item, i) => (i === index ? { ...item, [field]: coerce(item[field], text) } : item)));
  const blank = Object.fromEntries(fields.map((f) => [f, typeof items[0]?.[f] === 'number' ? 0 : '']));
  return (
    <section className="space-y-2">
      <h4 className="text-xs font-medium tracking-wide text-muted uppercase">
        {name} · {items.length}
      </h4>
      {items.map((item, index) => (
        <div key={index} className="flex items-start gap-2 rounded-lg border border-line-2 bg-card p-2">
          <div className="grid min-w-0 flex-1 gap-2 sm:grid-cols-2">
            {fields.map((field) => (
              <label key={field} className="min-w-0 space-y-1 text-xs text-muted">
                {field}
                <input
                  aria-label={`${name} ${index + 1} ${field}`}
                  className={INPUT_CLASS}
                  value={shown(item[field])}
                  onChange={(e) => update(index, field, e.target.value)}
                />
              </label>
            ))}
          </div>
          <Button
            aria-label={`Remove ${name} ${index + 1}`}
            onClick={() => onChange(items.filter((_, i) => i !== index))}
          >
            <Trash2 aria-hidden size={14} />
          </Button>
        </div>
      ))}
      <Button onClick={() => onChange([...items, { ...blank }])}>
        <Plus aria-hidden size={14} /> Add {name} item
      </Button>
    </section>
  );
}
