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
    <aside aria-label="Palette" className="flex flex-col gap-3">
      <h3 className="text-xs font-medium tracking-wide text-muted uppercase">Add a step</h3>
      <button
        type="button"
        disabled={disabled}
        onClick={onAddAgentStep}
        className="rounded-lg border-2 border-event-model bg-surface px-3 py-2 text-left text-sm disabled:opacity-50"
      >
        <span className="block font-medium">Agent step</span>
        <span className="text-xs text-muted">A model with a skill and tools</span>
      </button>
      <h3 className="mt-2 text-xs font-medium tracking-wide text-muted uppercase">Tool steps</h3>
      <ul className="flex flex-col gap-1.5">
        {active.map((tool) => (
          <li key={tool.name}>
            <button
              type="button"
              disabled={disabled}
              onClick={() => onAddTool(tool.name, tool.latest_version)}
              className="w-full rounded-lg border border-event-input bg-surface px-3 py-1.5 text-left disabled:opacity-50"
            >
              <span className="block font-mono text-xs">{tool.name}</span>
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
