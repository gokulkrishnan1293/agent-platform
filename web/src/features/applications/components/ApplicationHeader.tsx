import { Button, Pill } from '../../../ui';
import type { SaveState } from '../../agents';
import type { Application } from '../types';
import { CopyApplication } from './CopyApplication';
import { DeleteApplication } from './DeleteApplication';
import { RenameApplication } from './RenameApplication';
import { RunApplication } from './RunApplication';

const SAVE_LABEL: Record<SaveState, string> = {
  saved: 'Draft saved',
  unsaved: 'Unsaved changes',
  saving: 'Saving…',
  failed: 'Save failed',
};

type Props = {
  application: Application;
  state: SaveState;
  errors: number;
  viewing: string | null;
  onDraft: () => void;
  onPublish: () => void;
  onCopied: (name: string) => void;
  onRenamed: (name: string) => void;
  onDeleted: () => void;
};

/** Name, status, objective, the live version, the draft's state; Run, Copy, Rename, Delete and Publish. */
export function ApplicationHeader(props: Props) {
  const { application, state, errors, viewing, onDraft, onPublish, onCopied, onRenamed, onDeleted } = props;
  const unpublished = application.draft?.unpublished_changes;
  return (
    <header className="flex flex-col gap-1">
      <div className="flex flex-wrap items-center gap-3">
        <h2 className="font-serif text-4xl break-all">{application.name}</h2>
        <Pill tone={application.status === 'active' ? 'good' : 'warn'}>{application.status}</Pill>
        <span className="font-mono text-xs text-muted">
          {application.live_version ? `live ${application.live_version}` : 'nothing live yet'}
        </span>
        <span className="ml-auto flex items-center gap-3">
          <RunApplication application={application} />
          <CopyApplication application={application} onCopied={onCopied} />
          <RenameApplication name={application.name} onRenamed={onRenamed} />
          <DeleteApplication name={application.name} onDeleted={onDeleted} />
          {viewing ? (
            <>
              <span className="text-xs text-muted">Viewing {viewing} (read-only)</span>
              <Button onClick={onDraft}>Back to draft</Button>
            </>
          ) : (
            <>
              <span className={`text-xs ${state === 'failed' || errors ? 'text-danger' : 'text-muted'}`}>
                {SAVE_LABEL[state]}
                {errors ? ` · ${errors} ${errors === 1 ? 'problem' : 'problems'}` : ''}
                {!errors && unpublished ? ' · unpublished changes' : ''}
              </span>
              <Button variant="primary" disabled={state !== 'saved' || errors > 0} onClick={onPublish}>
                Publish
              </Button>
            </>
          )}
        </span>
      </div>
      <p className="text-sm text-ink-2">{application.description || 'No objective written yet.'}</p>
      <p className="font-mono text-xs text-muted">{application.id}</p>
    </header>
  );
}
