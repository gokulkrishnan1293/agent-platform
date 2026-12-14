import { Link } from 'react-router-dom';

import { AgentMark, Button, Pill } from '../../../ui';
import type { SaveState, VersionSummary } from '../../agents';

type Props = {
  name: string;
  versions: VersionSummary[];
  viewing: string | null;
  onView: (version: string | null) => void;
  state: SaveState;
  errors: number;
  onPublish: () => void;
  onRunEvals: () => void;
};

const SAVE_LABEL = { saved: 'Saved', unsaved: 'Unsaved…', saving: 'Saving…', failed: 'Save failed' } as const;

/** Name, draft-or-version selector, save state and Publish. */
export function BuilderHeader({
  name,
  versions,
  viewing,
  onView,
  state,
  errors,
  onPublish,
  onRunEvals,
}: Props) {
  return (
    <header className="flex flex-wrap items-end gap-4">
      <div className="min-w-0">
        <Link to="/agents" className="text-xs text-link hover:underline">
          ← Agents
        </Link>
        <div className="mt-2 flex items-center gap-3">
          <AgentMark name={name} />
          <h1 className="font-serif text-4xl tracking-tight break-all sm:text-5xl">{name}</h1>
        </div>
      </div>
      <select
        aria-label="Version"
        value={viewing ?? 'draft'}
        onChange={(e) => onView(e.target.value === 'draft' ? null : e.target.value)}
        className="mb-1 rounded-lg border border-line bg-surface px-3 py-2 font-mono text-xs"
      >
        <option value="draft">draft</option>
        {versions.map((v) => (
          <option key={v.version} value={v.version}>
            {v.version}
            {v.status === 'deprecated' ? ' (deprecated)' : ''}
          </option>
        ))}
      </select>
      <div className="mb-1 ml-auto flex flex-wrap items-center gap-3">
        {viewing ? (
          <Pill>Read-only: published version</Pill>
        ) : (
          <>
            <span
              aria-live="polite"
              className={`text-xs ${state === 'failed' ? 'text-danger' : 'text-muted'}`}
            >
              {SAVE_LABEL[state]}
            </span>
            {errors > 0 && (
              <Pill tone="bad">
                {errors} error{errors === 1 ? '' : 's'}
              </Pill>
            )}
            <Button onClick={onRunEvals}>Run evals</Button>
            <Button variant="primary" disabled={state !== 'saved'} onClick={onPublish}>
              Publish
            </Button>
          </>
        )}
      </div>
    </header>
  );
}
