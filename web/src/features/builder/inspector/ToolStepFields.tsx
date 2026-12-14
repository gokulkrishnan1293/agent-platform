import type { ToolStep } from '../../../lib/contracts';
import { Field, INPUT_CLASS } from '../../../ui';
import { useTools } from '../../tools';
import { versionChoices } from './toolVersion';

type Props = { step: ToolStep; onChange: (step: ToolStep) => void };

/** Which tool a tool step calls, and at which version (a major follows minor releases). */
export function ToolStepFields({ step, onChange }: Props) {
  const tools = useTools();
  const catalog = tools.data ?? [];
  const current = catalog.find((tool) => tool.name === step.tool.name);
  const choices = versionChoices(current?.versions ?? [step.tool.version]);
  return (
    <div className="grid grid-cols-[1fr_7rem] gap-2">
      <Field label="Tool" htmlFor="step-tool">
        <select
          id="step-tool"
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={step.tool.name}
          onChange={(e) => {
            const tool = catalog.find((t) => t.name === e.target.value);
            const version = tool?.latest_version.split('.')[0] ?? '1';
            onChange({ ...step, tool: { name: e.target.value, version } });
          }}
        >
          {!current && <option value={step.tool.name}>{step.tool.name} (not in the registry)</option>}
          {catalog.map((tool) => (
            <option key={tool.name} value={tool.name}>
              {tool.name}
            </option>
          ))}
        </select>
      </Field>
      <Field label="Version" htmlFor="step-tool-version">
        <select
          id="step-tool-version"
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={step.tool.version}
          onChange={(e) => onChange({ ...step, tool: { ...step.tool, version: e.target.value } })}
        >
          {[...new Set([step.tool.version, ...choices])].map((v) => (
            <option key={v} value={v}>
              {v.includes('.') ? v : `${v}.x`}
            </option>
          ))}
        </select>
      </Field>
    </div>
  );
}
