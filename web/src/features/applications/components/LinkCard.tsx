import { AgentMark, Button, Pill } from '../../../ui';
import type { LinkedAgent } from '../types';

type Props = { link: LinkedAgent; latest?: string | null; onEdit: () => void };

/** One linked agent: pinned version, memory mode, feedback policy at a glance. */
export function LinkCard({ link, latest, onEdit }: Props) {
  const policy = link.feedback_policy;
  const newer = latest && latest !== link.pinned_version;
  return (
    <article className="flex flex-col gap-3 rounded-2xl border border-line bg-surface p-5 shadow-sm">
      <header className="flex flex-wrap items-center gap-3">
        <AgentMark name={link.agent} small />
        <h3 className="font-serif text-2xl">{link.agent}</h3>
        <span className="font-mono text-xs text-muted">@{link.pinned_version}</span>
        {link.version_status === 'deprecated' && <Pill tone="warn">deprecated version</Pill>}
        {newer && <Pill tone="neutral">{latest} available</Pill>}
        {link.to_review > 0 && <Pill tone="memory">{link.to_review} to review</Pill>}
        <Button className="ml-auto" onClick={onEdit}>
          Re-pin or edit
        </Button>
      </header>
      <dl className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
        <Fact label="Memory" value={link.memory_mode} />
        <Fact label="Window" value={`${policy?.window_days ?? 30} days`} />
        <Fact
          label="Mapper"
          value={policy?.mapper ? `${policy.mapper.name}@${policy.mapper.version}` : 'none'}
        />
        <Fact
          label="Compared"
          value={policy ? Object.keys(policy.collections).join(', ') || 'agent defaults' : 'agent defaults'}
        />
      </dl>
    </article>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-line-2 bg-card p-3">
      <dt className="text-xs text-muted">{label}</dt>
      <dd className="truncate font-mono text-xs">{value}</dd>
    </div>
  );
}
