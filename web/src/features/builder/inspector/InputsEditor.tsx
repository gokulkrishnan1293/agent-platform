import { useState } from 'react';

import type { JsonSchema, Step } from '../../../lib/contracts';
import { Button, INPUT_CLASS } from '../../../ui';
import type { RefOption } from '../../agents';
import { setInput } from '../definition/edit';
import { InputRow } from './InputRow';

type Props = {
  step: Step;
  options: RefOption[];
  /** A tool step's tool input schema: one row per field. Agent steps name their own inputs. */
  toolSchema?: JsonSchema;
  onChange: (change: (step: Step) => Step) => void;
};

export function InputsEditor({ step, options, toolSchema, onChange }: Props) {
  const [newName, setNewName] = useState('');
  const inputs = step.inputs ?? {};
  const properties = (toolSchema?.properties ?? {}) as Record<string, JsonSchema>;
  const required = new Set((toolSchema?.required as string[] | undefined) ?? []);
  const names = [...new Set([...Object.keys(properties), ...Object.keys(inputs)])];
  const set = (name: string) => (value: unknown) => onChange((s) => setInput(s, name, value));
  const add = () => {
    if (/^[A-Za-z_][A-Za-z0-9_]*$/.test(newName)) set(newName)('');
    setNewName('');
  };
  return (
    <div className="flex flex-col gap-3">
      {names.length === 0 && <p className="text-xs text-muted">No inputs.</p>}
      {names.map((name) => (
        <InputRow
          key={name}
          name={name}
          value={inputs[name]}
          schema={properties[name]}
          required={required.has(name)}
          options={options}
          onChange={set(name)}
          onRemove={!toolSchema || !(name in properties) ? () => set(name)(undefined) : undefined}
        />
      ))}
      {!toolSchema && (
        <div className="flex gap-2">
          <input
            aria-label="New input name"
            placeholder="input name"
            className={`${INPUT_CLASS} font-mono text-xs`}
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
          />
          <Button onClick={add} disabled={!newName}>
            Add input
          </Button>
        </div>
      )}
    </div>
  );
}
