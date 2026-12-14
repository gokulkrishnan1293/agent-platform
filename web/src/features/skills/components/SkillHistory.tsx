import { useState } from 'react';

import { formatTime } from '../../../lib/format';
import { Pill } from '../../../ui';
import type { SkillVersion } from '../api';
import { SkillDiffView } from './SkillDiffView';

/** Versions with "used by", and a diff between any two. */
export function SkillHistory({ name, versions }: { name: string; versions: SkillVersion[] }) {
  const key = (v: SkillVersion) => (v.status === 'draft' ? 'draft' : String(v.version));
  const [from, setFrom] = useState(versions[1] ? key(versions[1]) : '');
  const [to, setTo] = useState(versions[0] ? key(versions[0]) : '');
  const picker = (value: string, set: (v: string) => void, label: string) => (
    <select
      aria-label={label}
      value={value}
      onChange={(e) => set(e.target.value)}
      className="rounded-md border border-line px-2 py-1 font-mono text-xs"
    >
      {versions.map((v) => (
        <option key={key(v)} value={key(v)}>
          {v.status === 'draft' ? `draft (v${v.version})` : `v${v.version}`}
        </option>
      ))}
    </select>
  );
  return (
    <div className="flex flex-col gap-4">
      <ul className="flex flex-col gap-2">
        {versions.map((v) => (
          <li key={key(v)} className="rounded-lg border border-line-2 p-3 text-sm">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono">v{v.version}</span>
              <Pill tone={v.status === 'published' ? 'good' : 'warn'}>{v.status}</Pill>
              <span className="text-xs text-muted">{formatTime(v.published_at ?? v.created_at)}</span>
              <span className="ml-auto font-mono text-xs text-muted">{v.sha256.slice(0, 10)}</span>
            </div>
            {v.note && <p className="mt-1 text-ink-2">{v.note}</p>}
            <p className="mt-1 text-xs text-muted">Used by: {v.used_by.join(', ') || 'no agent yet'}</p>
          </li>
        ))}
      </ul>
      {versions.length > 1 && (
        <section className="flex flex-col gap-2">
          <div className="flex flex-wrap items-center gap-2 text-sm">
            Diff {picker(from, setFrom, 'Diff from')} → {picker(to, setTo, 'Diff to')}
          </div>
          <SkillDiffView name={name} from={from} to={to} />
        </section>
      )}
    </div>
  );
}
