import { Button } from '../../../ui';
import type { MemoryItem } from '../types';

type Proposed = { text: string; run_id: string };

/** Other wordings from runs that supported an agent-written lesson; a reviewer may adopt one. */
export function ProposedWordings({
  item,
  busy,
  onUse,
}: {
  item: MemoryItem;
  busy?: boolean;
  onUse?: (text: string) => void;
}) {
  const proposed = (item.body?.proposed_texts ?? []) as Proposed[];
  if (!proposed.length) return null;
  return (
    <section className="space-y-1 text-xs">
      <h4 className="font-medium text-muted">Proposed wordings</h4>
      <ul className="space-y-1">
        {proposed.map((p) => (
          <li key={p.run_id + p.text} className="flex items-start gap-2">
            <span className="flex-1 break-words">{p.text}</span>
            {onUse && (
              <Button disabled={busy} onClick={() => onUse(p.text)}>
                Use this wording
              </Button>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
