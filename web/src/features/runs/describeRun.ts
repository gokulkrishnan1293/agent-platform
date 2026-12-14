import { type Run, type TraceEvent } from './api';

// A fan-out may finish in any order. Count distinct indexes, not the highest index seen.
export function describeRun(run: Run, events: TraceEvent[], items: Run['items']) {
  const caption = run.mode.replaceAll('_', ' ') + ' · ' + new Date(run.queued_at).toLocaleString();
  const count = items?.length ?? 0;
  if (run.status === 'succeeded') {
    const collection = items?.[0]?.collection;
    const label =
      collection && count > 1 && items?.every((item) => item.collection === collection)
        ? collection.replaceAll('_', ' ')
        : count === 1
          ? 'item'
          : 'items';
    return {
      headline: count ? `${count.toLocaleString()} ${label} returned` : 'Run completed',
      caption,
      count,
    };
  }
  if (run.status !== 'running') {
    const headline =
      run.status === 'queued'
        ? 'Waiting for worker'
        : run.status === 'cancelled'
          ? 'Run cancelled'
          : 'Run failed';
    return { headline, caption: run.error?.message ?? caption, count: 0 };
  }
  const newest = [...events].reverse();
  const step = newest.find((e) => e.step_id)?.step_id;
  const finished = new Set(
    events
      .filter(
        (e) =>
          e.step_id === step &&
          e.kind === 'step_finished' &&
          e.data.status === 'succeeded' &&
          e.item_index != null,
      )
      .map((e) => e.item_index),
  );
  const latest = newest.find((e) => e.data.tool || e.data.model);
  const call = latest?.data.tool ?? latest?.data.model;
  const detail = [
    finished.size ? `${finished.size} ${finished.size === 1 ? 'item' : 'items'} completed` : null,
    call ? 'Last call · ' + call : null,
  ]
    .filter(Boolean)
    .join(' · ');
  const last = events.at(-1);
  const headline =
    last?.kind === 'validation' || last?.kind === 'run_finished'
      ? 'Finalizing run'
      : step
        ? 'Running step · ' + step.replaceAll('_', ' ')
        : 'Starting run';
  return { headline, caption: detail || caption, count: finished.size };
}
