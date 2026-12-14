import { formatCount } from '../../../lib/format';
import { Pill } from '../../../ui';
import type { AgentSummary } from '../types';

type Props = { agents: AgentSummary[]; running: (name: string) => number; onOpen: (name: string) => void };

const HEAD = 'px-4 py-2.5 text-left text-xs font-medium text-muted';
const CELL = 'border-t border-line-2 px-4 py-3';

/** The library as a table (the Cards · Table switch): one row per published agent. */
export function AgentTable({ agents, running, onOpen }: Props) {
  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-surface shadow-sm">
      <table className="w-full text-sm">
        <thead className="bg-card">
          <tr>
            <th className={HEAD}>Agent</th>
            <th className={HEAD}>Version</th>
            <th className={HEAD}>Status</th>
            <th className={`${HEAD} text-right`}>Runs · 30d</th>
            <th className={`${HEAD} text-right`}>Tokens · 30d</th>
            <th className={HEAD}>Waiting</th>
          </tr>
        </thead>
        <tbody>
          {agents.map((agent) => (
            <tr key={agent.name} className="hover:bg-soft">
              <td className={CELL}>
                <button type="button" onClick={() => onOpen(agent.name)} className="text-left">
                  <span className="block font-serif text-lg leading-tight">{agent.name}</span>
                  <span className="line-clamp-1 text-xs text-muted">{agent.description}</span>
                </button>
              </td>
              <td className={`${CELL} font-mono text-xs`}>{agent.latest_version}</td>
              <td className={CELL}>{running(agent.name) ? <Pill tone="good">Running</Pill> : 'Idle'}</td>
              <td className={`${CELL} text-right`}>{formatCount(agent.activity?.runs ?? 0)}</td>
              <td className={`${CELL} text-right`}>{formatCount(agent.activity?.tokens ?? 0)}</td>
              <td className={CELL}>
                {agent.to_review ? <Pill tone="memory">{agent.to_review} to review</Pill> : '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
