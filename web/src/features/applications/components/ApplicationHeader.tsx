import { Button, MoreMenu, ObjectHeader, Pill } from '../../../ui';
import type { SaveState } from '../../agents';
import type { Application } from '../types';
import { CopyApplication } from './CopyApplication';
import { DeleteApplication } from './DeleteApplication';
import { RenameApplication } from './RenameApplication';
import { RunApplication } from './RunApplication';

const SAVE_LABEL: Record<SaveState, string> = {
  saved: 'Saved',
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

/** The application's object-page header: name, live version, draft state; Run and Publish; the rest in ⋯. */
export function ApplicationHeader(props: Props) {
  const { application, state, errors, viewing, onDraft, onPublish, onCopied, onRenamed, onDeleted } = props;
  const unpublished = application.draft?.unpublished_changes;
  const draft = errors
    ? { tone: 'bad' as const, text: `Draft · ${errors} problem${errors === 1 ? '' : 's'}` }
    : unpublished
      ? { tone: 'warn' as const, text: 'Draft · changes not published' }
      : { tone: 'neutral' as const, text: 'Draft · same as live' };
  return (
    <ObjectHeader
      crumbs={[{ to: '/applications', label: 'Applications' }]}
      current={application.name}
      title={application.name}
      meta={
        <>
          <Pill tone={application.live_version ? 'good' : 'neutral'}>
            {application.live_version ? `live ${application.live_version}` : 'nothing live yet'}
          </Pill>
          {application.status === 'paused' && <Pill tone="warn">paused</Pill>}
          {viewing ? <Pill>Viewing {viewing} (read-only)</Pill> : <Pill tone={draft.tone}>{draft.text}</Pill>}
          {!viewing && (
            <span
              aria-live="polite"
              className={`text-xs ${state === 'failed' ? 'text-danger' : 'text-muted'}`}
            >
              {SAVE_LABEL[state]}
            </span>
          )}
        </>
      }
      actions={
        <>
          <RunApplication application={application} />
          {viewing ? (
            <Button onClick={onDraft}>Back to draft</Button>
          ) : (
            <Button variant="primary" disabled={state !== 'saved' || errors > 0} onClick={onPublish}>
              Publish…
            </Button>
          )}
          <MoreMenu label="More: copy, rename, delete">
            <CopyApplication application={application} onCopied={onCopied} />
            <RenameApplication name={application.name} onRenamed={onRenamed} />
            <DeleteApplication name={application.name} onDeleted={onDeleted} />
          </MoreMenu>
        </>
      }
    >
      <p className="text-[13px] text-ink-2">{application.description || 'No objective written yet.'}</p>
    </ObjectHeader>
  );
}
