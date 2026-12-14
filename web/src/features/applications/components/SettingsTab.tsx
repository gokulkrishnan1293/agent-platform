import { useState } from 'react';
import { Button, Field, INPUT_CLASS, Panel } from '../../../ui';
import { useApplicationChange } from '../hooks/useApplications';
import type { Application } from '../types';

/** Objective and status. A paused application refuses new runs; feedback for earlier runs still lands. */
export function SettingsTab({ application }: { application: Application }) {
  const [objective, setObjective] = useState(application.description ?? '');
  const { update } = useApplicationChange();
  const paused = application.status === 'paused';
  return (
    <Panel>
      <div className="flex max-w-2xl flex-col gap-4">
        <Field label="Objective" htmlFor="application-objective">
          <textarea
            id="application-objective"
            rows={3}
            maxLength={2000}
            className={INPUT_CLASS}
            value={objective}
            onChange={(e) => setObjective(e.target.value)}
          />
        </Field>
        <div className="flex flex-wrap gap-2">
          <Button
            variant="primary"
            disabled={update.isPending || objective === (application.description ?? '')}
            onClick={() => update.mutate({ name: application.name, description: objective })}
          >
            Save objective
          </Button>
          <Button
            disabled={update.isPending}
            onClick={() => update.mutate({ name: application.name, status: paused ? 'active' : 'paused' })}
          >
            {paused ? 'Resume runs' : 'Pause runs'}
          </Button>
        </div>
        {update.error && (
          <p role="alert" className="text-sm text-danger">
            {update.error.message}
          </p>
        )}
        <p className="text-xs text-muted">
          Access tokens and budgets come with the auth layer in front of the API (docs/12-api.md#auth).
        </p>
      </div>
    </Panel>
  );
}
