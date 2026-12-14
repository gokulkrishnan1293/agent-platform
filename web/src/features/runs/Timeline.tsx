import { useState } from 'react';
import { colors, duration, title, type View } from './api';

export function Timeline({ events, selected, select }: View) {
  const [filter, set] = useState('');
  const kinds = [...new Set(events.map((e) => e.kind))];
  const steps = [...new Set(events.map((e) => e.step_id ?? 'Run'))];
  const visible = events.filter((e) => !filter || e.kind === filter);
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-1.5">
        {['', ...kinds].map((k) => (
          <button
            key={k}
            aria-pressed={filter === k}
            className="rounded-full border border-line bg-surface px-3 py-1 text-xs aria-pressed:bg-ink aria-pressed:text-white"
            onClick={() => set(k)}
          >
            {k.replaceAll('_', ' ') || 'All'} ·{' '}
            {k ? events.filter((e) => e.kind === k).length : events.length}
          </button>
        ))}
      </div>
      <div className="max-h-[60vh] overflow-auto rounded-xl border border-line bg-surface p-3">
        <div
          className="relative grid min-w-full gap-x-3"
          style={{ gridTemplateColumns: `repeat(${steps.length}, minmax(10rem,1fr))` }}
        >
          {steps.map((step) => (
            <div
              key={step}
              className="sticky top-0 z-10 truncate border-b border-line bg-surface py-2 text-xs font-semibold"
            >
              {step}
            </div>
          ))}
          {visible.map((e, i) => {
            const from = steps.indexOf(visible[i - 1]?.step_id ?? 'Run');
            const to = steps.indexOf(e.step_id ?? 'Run');
            return i > 0 && from !== to ? (
              <div
                aria-hidden="true"
                key={'line-' + e.id}
                className="pointer-events-none self-start border-t border-dashed border-dot"
                style={{
                  gridRow: i + 2,
                  gridColumn: Math.min(from, to) + 1 + ' / ' + (Math.max(from, to) + 2),
                }}
              />
            ) : null;
          })}
          {visible.map((e, i) => (
            <button
              key={e.id}
              style={{ gridColumn: steps.indexOf(e.step_id ?? 'Run') + 1, gridRow: i + 2 }}
              className={`my-0.5 truncate rounded-lg border-l-4 px-2 py-2 text-left text-xs aria-pressed:ring-2 aria-pressed:ring-ink ${colors[e.kind] ?? 'border-line bg-soft'}`}
              aria-pressed={selected === e.seq}
              onClick={() => select(e.seq)}
            >
              #{e.seq} · {title(e)} {e.duration_ms !== undefined && duration(e.duration_ms)}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
