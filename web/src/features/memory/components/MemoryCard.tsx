import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { Button, Pill, type PillTone } from '../../../ui';
import type { ReviewAction } from '../api';
import type { MemoryItem } from '../types';
import { ProposedWordings } from './ProposedWordings';

const STATUS: Record<string, PillTone> = { candidate: 'warn', active: 'good', retired: 'neutral' };

type Props = {
  item: MemoryItem;
  busy?: boolean;
  onReview?: (action: ReviewAction) => void;
  onEdit?: () => void;
  onUseWording?: (text: string) => void;
  extra?: ReactNode;
};

/** One memory item: kind, status, text, keys, counters, provenance and the actions its state allows. */
export function MemoryCard({ item, busy, onReview, onEdit, onUseWording, extra }: Props) {
  const editable = item.kind === 'lesson' || item.kind === 'fact';
  const runs = item.provenance.run_ids ?? [];
  return (
    <article className="space-y-3 rounded-xl border border-line bg-surface p-4 shadow-sm">
      <div className="flex flex-wrap items-center gap-2">
        <Pill tone="memory">{item.kind}</Pill>
        <Pill tone={STATUS[item.status] ?? 'neutral'}>{item.status}</Pill>
        {item.provenance.written_by === 'agent' && <Pill>written by the agent</Pill>}
        {item.flag && <Pill tone="warn">{item.flag}</Pill>}
        <span className="ml-auto font-mono text-xs text-muted">{item.id.slice(-8)}</span>
      </div>
      <p className="text-sm leading-relaxed break-words">{item.text || <em>Text dropped</em>}</p>
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
        {Object.entries(item.keys).map(([k, v]) => (
          <span key={k} className="font-mono">
            {k}={String(v)}
          </span>
        ))}
        {item.case_count != null && <span>{item.case_count} cases</span>}
        <span>loaded {item.uses}×</span>
        <span>
          helped {item.helped} · hurt {item.hurt}
        </span>
        <span>from {item.provenance.agent_version}</span>
        <span>{new Date(item.created_at).toLocaleString()}</span>
      </div>
      <ProposedWordings item={item} busy={busy} onUse={onUseWording} />
      {runs.length > 0 && (
        <p className="flex flex-wrap gap-2 text-xs">
          {runs.slice(0, 5).map((id) => (
            <Link key={id} className="font-mono text-accent hover:underline" to={'/runs/' + id}>
              {id.slice(-8)}
            </Link>
          ))}
        </p>
      )}
      {(onReview || onEdit || extra) && (
        <div className="flex flex-wrap gap-2 border-t border-line-2 pt-3">
          {onReview && editable && item.status !== 'active' && (
            <Button variant="primary" disabled={busy} onClick={() => onReview('approve')}>
              Approve
            </Button>
          )}
          {onReview && ['candidate', 'active'].includes(item.status) && item.kind !== 'episode' && (
            <Button disabled={busy} onClick={() => onReview('retire')}>
              Retire
            </Button>
          )}
          {onEdit && editable && (
            <Button disabled={busy} onClick={onEdit}>
              Edit
            </Button>
          )}
          {extra}
        </div>
      )}
    </article>
  );
}
