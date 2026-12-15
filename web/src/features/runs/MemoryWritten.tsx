import { Pill, type PillTone } from '../../ui';
import type { Data } from './api';

const TONES: Record<string, PillTone> = {
  saved: 'good',
  supported: 'good',
  already_known: 'neutral',
  rejected: 'warn',
};
const REASONS: Record<string, string> = {
  retired: 'a reviewer retired this lesson',
  given_to_this_run: 'this run was given the lesson, so it cannot confirm it',
  same_case: 'this case already supports it',
  identifier_found: 'the text looked like it held an identifier',
  limit_reached: 'the step used up its writes',
};

/** What a `remember` call asked to save, and what memory did with it. */
export function MemoryWritten({ data }: { data: Data }) {
  const item = data.items?.[0];
  return (
    <section className="space-y-2 text-xs">
      <h4 className="font-semibold">Remember · {data.scope}</h4>
      {data.text && <p className="text-sm break-words">{data.text}</p>}
      <p className="flex flex-wrap items-center gap-2">
        {data.result && <Pill tone={TONES[data.result] ?? 'neutral'}>{data.result.replace('_', ' ')}</Pill>}
        {data.reason && <span className="text-muted">{REASONS[data.reason] ?? data.reason}</span>}
        {data.matched_by && (
          <span className="text-muted">
            matched by {data.matched_by}
            {data.similarity != null && ` (${data.similarity.toFixed(2)})`}
          </span>
        )}
      </p>
      {item && (
        <p className="font-mono text-muted">
          {item.kind ?? 'memory'} {item.memory_id}
        </p>
      )}
    </section>
  );
}
