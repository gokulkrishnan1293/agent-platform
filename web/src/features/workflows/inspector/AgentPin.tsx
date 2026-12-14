import type { WorkflowAgentStep } from '../../../lib/contracts';
import { Field, INPUT_CLASS } from '../../../ui';
import { useAgent, useAgentVersion } from '../../agents';
import type { FeedbackPolicy } from '../../applications/types';
import { PolicyField } from './PolicyField';

type Props = { step: WorkflowAgentStep; readOnly: boolean; onChange: (step: WorkflowAgentStep) => void };

/** The agent's pinned version, its memory mode in this application, and its feedback policy. */
export function AgentPin({ step, readOnly, onChange }: Props) {
  const agent = useAgent(step.agent.name);
  const pinned = useAgentVersion(step.agent.name, step.agent.version);
  const published = agent.data?.published ?? [];
  const versions = [...new Set([step.agent.version, ...published.map((v) => v.version)])];
  const label = (v: string) =>
    published.find((p) => p.version === v)?.status === 'deprecated' ? `${v} (deprecated)` : v;
  const newest = agent.data?.latest_version;
  return (
    <div className="flex flex-col gap-3">
      <div className="grid grid-cols-[1fr_7rem] gap-2">
        <Field
          label="Version"
          htmlFor="pin-version"
          hint={newest && newest !== step.agent.version ? `${newest} available` : undefined}
        >
          <select
            id="pin-version"
            disabled={readOnly}
            className={`${INPUT_CLASS} font-mono text-xs`}
            value={step.agent.version}
            onChange={(e) => onChange({ ...step, agent: { ...step.agent, version: e.target.value } })}
          >
            {versions.map((v) => (
              <option key={v} value={v}>
                {label(v)}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Memory" htmlFor="pin-memory">
          <select
            id="pin-memory"
            disabled={readOnly}
            className={INPUT_CLASS}
            value={step.memory_mode ?? 'on'}
            onChange={(e) => onChange({ ...step, memory_mode: e.target.value as 'on' | 'off' })}
          >
            <option value="on">on</option>
            <option value="off">off</option>
          </select>
        </Field>
      </div>
      {!readOnly && (
        <PolicyField
          policy={(step.feedback_policy as FeedbackPolicy | null | undefined) ?? null}
          definition={pinned.data?.definition}
          onChange={(policy) => onChange({ ...step, feedback_policy: policy ?? undefined })}
        />
      )}
    </div>
  );
}
