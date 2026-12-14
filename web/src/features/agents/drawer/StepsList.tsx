import { Link } from 'react-router-dom';

import type { AgentDefinition } from '../../../lib/contracts';
import { useAgent } from '../hooks/useAgents';
import { Pill } from '../../../ui';

const LOCKED_BEFORE = ['load_memory'];
const LOCKED_AFTER = ['validate_output', 'write_episode'];

/** The steps as a vertical list, with the runtime's locked steps around them. */
export function StepsList({ definition, name }: { definition: AgentDefinition; name: string }) {
  const counts = useAgent(name).data?.step_counts;
  return (
    <div className="flex flex-col gap-3">
      <ol className="flex flex-col gap-2">
        {LOCKED_BEFORE.map((id) => (
          <Locked key={id} id={id} />
        ))}
        {definition.steps.map((step) => (
          <li key={step.id} className="flex items-center gap-3 rounded-lg border border-line-2 p-3">
            <Pill tone={step.type === 'agent' ? 'good' : 'neutral'}>{step.type}</Pill>
            <span className="font-mono text-sm">{step.id}</span>
            <span className="font-mono text-xs text-muted">
              {step.type === 'tool'
                ? `${step.tool.name}@${step.tool.version}`
                : `${step.skill.name} v${step.skill.version}`}
            </span>
            <span className="text-xs text-muted">{counts?.[step.id] ?? 0} runs</span>
            {step.for_each && (
              <span className="ml-auto font-mono text-xs text-link">for_each {step.for_each}</span>
            )}
          </li>
        ))}
        {LOCKED_AFTER.map((id) => (
          <Locked key={id} id={id} />
        ))}
      </ol>
      <p className="text-xs text-muted">Distinct runs per step over the last 30 days.</p>
      <Link to={`/agents/${name}`} className="text-sm text-link hover:underline">
        Open in the builder
      </Link>
    </div>
  );
}

function Locked({ id }: { id: string }) {
  return (
    <li className="flex items-center gap-3 rounded-lg border-2 border-event-input bg-soft p-3">
      <Pill>locked</Pill>
      <span className="font-mono text-sm text-muted">{id}</span>
    </li>
  );
}
