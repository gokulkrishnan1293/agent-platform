import { useNavigate } from 'react-router-dom';

import { AgentMark, Button, MoreMenu, ObjectHeader, Pill } from '../../../ui';
import { type AgentDetail, CopyAgent, DeleteAgent, RenameAgent, type SaveState } from '../../agents';

type Props = {
  name: string;
  agent: AgentDetail | undefined;
  viewing: string | null;
  onView: (version: string | null) => void;
  state: SaveState;
  errors: number;
  onPublish: () => void;
  onRunEvals: () => void;
};

const SAVE_LABEL = { saved: 'Saved', unsaved: 'Unsaved…', saving: 'Saving…', failed: 'Save failed' } as const;

/** The agent page's header: name, draft-or-version selector, draft state, Run evals and Publish; ⋯ for
 *  Copy, Rename and Delete. */
export function BuilderHeader({ name, agent, viewing, onView, state, errors, onPublish, onRunEvals }: Props) {
  const navigate = useNavigate();
  const versions = agent?.published ?? [];
  return (
    <ObjectHeader
      crumbs={[{ to: '/agents', label: 'Agents' }]}
      current={name}
      title={
        <>
          <AgentMark name={name} small />
          {name}
        </>
      }
      meta={
        <>
          <select
            aria-label="Version"
            value={viewing ?? 'draft'}
            onChange={(e) => onView(e.target.value === 'draft' ? null : e.target.value)}
            className="rounded-lg border border-line bg-surface px-2.5 py-1.5 font-mono text-xs"
          >
            <option value="draft">draft</option>
            {versions.map((v) => (
              <option key={v.version} value={v.version}>
                {v.version}
                {v.status === 'deprecated' ? ' (deprecated)' : ''}
              </option>
            ))}
          </select>
          {viewing ? (
            <Pill>Read-only: published version</Pill>
          ) : (
            <>
              <Pill tone={errors ? 'bad' : 'neutral'}>
                {errors ? `Draft · ${errors} problem${errors === 1 ? '' : 's'}` : 'Draft'}
              </Pill>
              <span
                aria-live="polite"
                className={`text-xs ${state === 'failed' ? 'text-danger' : 'text-muted'}`}
              >
                {SAVE_LABEL[state]}
              </span>
            </>
          )}
        </>
      }
      actions={
        <>
          {!viewing && (
            <>
              <Button onClick={onRunEvals}>Run evals</Button>
              <Button variant="primary" disabled={state !== 'saved'} onClick={onPublish}>
                Publish…
              </Button>
            </>
          )}
          <MoreMenu label="More: copy, rename, delete">
            {agent && <CopyAgent agent={agent} />}
            <RenameAgent name={name} onRenamed={(next) => navigate('/agents/' + next, { replace: true })} />
            <DeleteAgent name={name} onDeleted={() => navigate('/agents')} />
          </MoreMenu>
        </>
      }
    />
  );
}
