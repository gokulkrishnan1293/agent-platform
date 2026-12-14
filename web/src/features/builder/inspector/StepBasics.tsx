import { useState } from 'react';

import type { Step } from '../../../lib/contracts';
import { Field, INPUT_CLASS } from '../../../ui';
import type { RefOption } from '../../agents';
import { setStepField } from '../definition/edit';
import { NumberInput } from './NumberInput';
import { RefSelect } from './RefSelect';

type Props = {
  step: Step;
  options: RefOption[];
  onChange: (step: Step) => void;
  onRename: (id: string) => void;
};

const ARRAY = new Set(['array']);

/** Id, description and for_each settings common to both step types. */
export function StepBasics({ step, options, onChange, onRename }: Props) {
  const [id, setId] = useState(step.id);
  const set = (key: string) => (value: unknown) => onChange(setStepField(step, key, value));
  const lists = options.filter((o) => !o.ref.startsWith('$item') && o.ref !== '$index');
  return (
    <div className="flex flex-col gap-3">
      <Field label="Step id" htmlFor="step-id" hint="Renaming doesn't update references to it.">
        <input
          id="step-id"
          className={`${INPUT_CLASS} font-mono`}
          value={id}
          onChange={(e) => setId(e.target.value)}
          onBlur={() => id !== step.id && onRename(id)}
          onKeyDown={(e) => e.key === 'Enter' && id !== step.id && onRename(id)}
        />
      </Field>
      <Field label="Description" htmlFor="step-description">
        <input
          id="step-description"
          className={INPUT_CLASS}
          value={step.description ?? ''}
          onChange={(e) => set('description')(e.target.value)}
        />
      </Field>
      <Field label="For each" htmlFor="step-for-each" hint="Run once per element of a list, in parallel.">
        <RefSelect
          id="step-for-each"
          value={step.for_each}
          options={lists}
          accepts={ARRAY}
          empty="Run once"
          onChange={set('for_each')}
        />
      </Field>
      {step.for_each && (
        <div className="grid grid-cols-2 gap-2">
          <Field label="Max concurrency" htmlFor="step-concurrency">
            <NumberInput
              id="step-concurrency"
              value={step.max_concurrency}
              onChange={set('max_concurrency')}
            />
          </Field>
          <Field label="On item error" htmlFor="step-on-error">
            <select
              id="step-on-error"
              className={INPUT_CLASS}
              value={step.on_item_error ?? 'fail'}
              onChange={(e) => set('on_item_error')(e.target.value)}
            >
              <option value="fail">fail the step</option>
              <option value="skip">skip (null)</option>
            </select>
          </Field>
        </div>
      )}
    </div>
  );
}
