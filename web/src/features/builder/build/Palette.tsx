import { Workflow, Wrench } from 'lucide-react';
import { useTools } from '../../tools';

type Props = {
  onAddAgentStep: () => void;
  onAddTool: (name: string, version: string) => void;
  disabled: boolean;
};

/** Add steps: an agent step, or a tool step for any active tool in the registry. */
export function Palette({ onAddAgentStep, onAddTool, disabled }: Props) {
  const tools = useTools();
  const active = (tools.data ?? []).filter((tool) => tool.status !== 'missing');
  return (
    <aside
      aria-label="Palette"
      className="flex min-w-0 flex-col gap-3 rounded-2xl border border-line bg-surface p-4 shadow-sm"
    >
      <h3 className="text-xs font-medium tracking-wide text-muted uppercase">Add a step</h3>
      <button
        type="button"
        disabled={disabled}
        onClick={onAddAgentStep}
        className="rounded-xl border border-accent/40 bg-accent-soft hover:border-accent px-3 py-2 text-left text-sm disabled:opacity-50"
      >
        <span className="flex items-center gap-2 font-medium text-accent-ink">
          <Workflow size={16} aria-hidden /> Agent step
        </span>
        <span className="text-xs text-muted">A model with a skill and tools</span>
      </button>
      <h3 className="mt-2 text-xs font-medium tracking-wide text-muted uppercase">Tool steps</h3>
      <ul className="grid grid-cols-2 gap-1.5 lg:grid-cols-1">
        {active.map((tool) => (
          <li className="min-w-0" key={tool.name}>
            <button
              type="button"
              disabled={disabled}
              onClick={() => onAddTool(tool.name, tool.latest_version)}
              className="w-full rounded-lg border border-line bg-card hover:border-accent px-3 py-1.5 text-left disabled:opacity-50"
            >
              <span className="flex items-center gap-2 font-mono text-xs">
                <Wrench size={14} className="shrink-0 text-muted" aria-hidden />
                <span className="truncate">{tool.name}</span>
              </span>
              <span className="flex gap-1 text-[11px] text-muted">
                v{tool.latest_version}
                {tool.metrics.degraded && <span className="text-warn">· degraded</span>}
              </span>
            </button>
          </li>
        ))}
      </ul>
      {tools.isError && <p className="text-xs text-danger">Couldn't load tools.</p>}
    </aside>
  );
}
