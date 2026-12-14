import { useEffect, useState } from 'react';
import { Button } from '../../ui';
import { colors, title, type View } from './api';

export function Replay({ events, selected, select }: View) {
  const [playing, play] = useState(false);
  const [speed, setSpeed] = useState(1);
  const current = selected || 1;
  const end = current >= events.length;
  useEffect(() => {
    const move = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLElement && e.target.closest('input,select,[role="tab"]')) return;
      if (e.key === 'ArrowLeft') select(Math.max(1, current - 1));
      if (e.key === 'ArrowRight') select(Math.min(events.length, current + 1));
    };
    window.addEventListener('keydown', move);
    return () => window.removeEventListener('keydown', move);
  }, [current, events.length, select]);
  useEffect(() => {
    if (!playing || end) return;
    const timer = setTimeout(() => {
      select(current + 1);
      if (current + 1 === events.length) play(false);
    }, 1200 / speed);
    return () => clearTimeout(timer);
  }, [current, end, playing, select, speed, events.length]);
  const steps = events.filter((e) => e.kind === 'step_started');
  return (
    <div className="space-y-5 rounded-2xl border border-line bg-surface p-5">
      <div className="flex flex-wrap items-center gap-2">
        <Button disabled={current === 1} onClick={() => select(current - 1)}>
          Previous
        </Button>
        <Button
          variant="primary"
          onClick={() => {
            if (end) select(1);
            play(end || !playing);
          }}
        >
          {playing && !end ? 'Pause' : end ? 'Restart' : 'Play'}
        </Button>
        <Button disabled={end} onClick={() => select(current + 1)}>
          Next
        </Button>
        <select aria-label="Playback speed" value={speed} onChange={(e) => setSpeed(Number(e.target.value))}>
          {[0.5, 1, 2, 4].map((n) => (
            <option key={n} value={n}>
              {n}×
            </option>
          ))}
        </select>
        <span className="ml-auto text-xs">
          {current} / {events.length}
        </span>
      </div>
      <input
        className="w-full accent-accent"
        aria-label="Replay event"
        type="range"
        min={1}
        max={events.length}
        value={current}
        onChange={(e) => select(Number(e.target.value))}
      />
      <div aria-live="polite" className="grid gap-2 sm:grid-cols-3">
        {[-1, 0, 1].map((d) => {
          const event = events[current + d - 1];
          return event ? (
            <button
              key={d}
              aria-current={d === 0}
              onClick={() => select(event.seq)}
              className={`min-h-28 rounded-xl border p-3 text-left text-sm break-words opacity-70 aria-current:opacity-100 aria-current:ring-2 aria-current:ring-ink ${colors[event.kind] ?? 'border-line bg-soft'}`}
            >
              <span className="mb-2 block text-xs">
                #{event.seq} · {event.kind}
              </span>
              {title(event)}
            </button>
          ) : (
            <div key={d} />
          );
        })}
      </div>
      <div className="flex flex-wrap gap-2">
        {steps.map((e) => (
          <Button key={e.id} onClick={() => select(e.seq)}>
            {e.step_id}
            {e.item_index !== undefined && ' · ' + (e.item_index + 1)}
          </Button>
        ))}
      </div>
    </div>
  );
}
