import { Cpu, Wrench } from 'lucide-react';

import { useAgents } from '../../agents';
import { useTools } from '../../tools';

type Props = {
  disabled: boolean;
  onAddAgent: (name: string, version: string) => void;
  onAddTool: (name: string, version: string) => void;
};

const ITEM =
  'w-full rounded-lg border border-line bg-card px-3 py-1.5 text-left hover:border-accent disabled:opacity-50';

/** Published agents (pinned at their newest version) and active tools, each added as a step. */
export function WorkflowPalette({ disabled, onAddAgent, onAddTool }: Props) {
  const agents = (useAgents().data ?? []).filter((a) => a.latest_version);
  const tools = (useTools().data ?? []).filter((t) => t.status !== 'missing');
  return (
    <aside
      aria-label="Palette"
      className="flex min-w-0 flex-col gap-3 rounded-2xl border border-line bg-surface p-4 shadow-sm"
    >
      <h3 className="text-xs font-medium tracking-wide text-muted uppercase">Agents</h3>
      {agents.length === 0 && <p className="text-xs text-muted">Publish an agent to use it here.</p>}
      <ul className="flex flex-col gap-1.5">
        {agents.map((agent) => (
          <li key={agent.name}>
            <button
              type="button"
              disabled={disabled}
              className={ITEM}
              onClick={() => onAddAgent(agent.name, agent.latest_version ?? '')}
            >
              <span className="flex items-center gap-2 font-mono text-xs text-accent-ink">
                <Cpu size={14} className="shrink-0" aria-hidden />
                <span className="truncate">{agent.name}</span>
              </span>
              <span className="text-[11px] text-muted">v{agent.latest_version}</span>
            </button>
          </li>
        ))}
      </ul>
      <h3 className="mt-2 text-xs font-medium tracking-wide text-muted uppercase">Tools</h3>
      <ul className="flex flex-col gap-1.5">
        {tools.map((tool) => (
          <li key={tool.name}>
            <button
              type="button"
              disabled={disabled}
              className={ITEM}
              onClick={() => onAddTool(tool.name, tool.latest_version)}
            >
              <span className="flex items-center gap-2 font-mono text-xs">
                <Wrench size={14} className="shrink-0 text-muted" aria-hidden />
                <span className="truncate">{tool.name}</span>
              </span>
              <span className="text-[11px] text-muted">v{tool.latest_version}</span>
            </button>
          </li>
        ))}
      </ul>
    </aside>
  );
}
