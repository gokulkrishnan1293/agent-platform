import { Pill, type PillTone } from '../../../ui';
import { useRunFeedback } from '../hooks/useRunFeedback';
import type { Outcome } from '../types';

const TONE: Record<Outcome, PillTone> = { confirmed: 'good', corrected: 'warn', extra: 'bad', missed: 'bad' };
type RunItem = { item_id: string; collection: string; index: number; memory_used?: string[] };

/** Per output item: the memory it cited and, once feedback is processed, its outcome. */
export function FeedbackOutcomes({ runId, items }: { runId: string; items: RunItem[] }) {
  const { data } = useRunFeedback(runId);
  const feedback = data?.feedback;
  const outcomes = new Map((feedback?.items ?? []).map((i) => [i.item_id, i]));
  const missed = (feedback?.items ?? []).filter((i) => i.outcome === 'missed');
  if (!items.length && !feedback) return null;
  return (
    <section aria-label="Item outcomes" className="space-y-2 text-sm">
      <h4 className="text-xs font-medium tracking-wide text-muted uppercase">
        Items
        {feedback &&
          ` · feedback revision ${feedback.revision} · ${feedback.status === 'queued' ? 'processing…' : feedback.status}`}
      </h4>
      {feedback?.error && <p className="text-danger">{feedback.error.message}</p>}
      <ul className="space-y-1">
        {items.map((item) => {
          const found = outcomes.get(item.item_id);
          return (
            <li key={item.item_id} className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-xs">
                {item.collection}[{item.index}]
              </span>
              {found && <Pill tone={TONE[found.outcome]}>{found.outcome}</Pill>}
              {found?.changed_fields.length ? (
                <span className="text-xs text-muted">changed {found.changed_fields.join(', ')}</span>
              ) : null}
              {item.memory_used?.map((id) => (
                <Pill key={id} tone="memory">
                  cited {id.slice(-8)}
                </Pill>
              ))}
            </li>
          );
        })}
        {missed.map((item, i) => (
          <li key={'missed' + i} className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs">{item.collection}</span>
            <Pill tone="bad">missed</Pill>
            <span className="truncate text-xs text-muted">{JSON.stringify(item.final_value)}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
