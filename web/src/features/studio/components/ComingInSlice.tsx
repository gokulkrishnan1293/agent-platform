import { Panel } from '../../../ui';

/** Stands in for an area until the roadmap slice that builds it (docs/roadmap.md). */
export function ComingInSlice({ area, slice }: { area: string; slice: number }) {
  return (
    <Panel>
      <p className="text-xs font-medium tracking-wide text-muted uppercase">{area}</p>
      <p className="mt-2 text-ink-2">
        Arrives in <span className="font-mono">slice {slice}</span> of the roadmap.
      </p>
    </Panel>
  );
}
