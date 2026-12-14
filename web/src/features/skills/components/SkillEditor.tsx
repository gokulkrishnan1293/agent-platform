import { useState } from 'react';

import { Button, INPUT_CLASS } from '../../../ui';
import type { SkillVersion } from '../api';
import { useSkillActions } from '../hooks/useSkills';
import { MarkdownPreview } from './MarkdownPreview';

type Props = { name: string; draft: SkillVersion | undefined; basis: string };

/** Edit the draft body (or start one from `basis`), preview it, save, publish. */
export function SkillEditor({ name, draft, basis }: Props) {
  const [body, setBody] = useState(draft?.body ?? basis);
  const [note, setNote] = useState(draft?.note ?? '');
  const [preview, setPreview] = useState(false);
  const { save, publish } = useSkillActions(name);
  const dirty = body !== (draft?.body ?? basis) || note !== (draft?.note ?? '');
  const label = draft ? `Draft v${draft.version}` : 'New draft';
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-mono text-xs text-muted">{label}</span>
        <div className="ml-auto flex gap-1">
          <Button onClick={() => setPreview(false)} aria-pressed={!preview}>
            Write
          </Button>
          <Button onClick={() => setPreview(true)} aria-pressed={preview}>
            Preview
          </Button>
        </div>
      </div>
      {preview ? (
        <MarkdownPreview body={body} />
      ) : (
        <textarea
          aria-label="Skill body (markdown)"
          rows={16}
          className={`${INPUT_CLASS} font-mono text-xs leading-relaxed`}
          value={body}
          onChange={(e) => setBody(e.target.value)}
        />
      )}
      <input
        aria-label="Change note"
        placeholder="What changed and why"
        className={INPUT_CLASS}
        value={note}
        onChange={(e) => setNote(e.target.value)}
      />
      <div className="flex flex-wrap items-center gap-2">
        <Button
          disabled={!body.trim() || !dirty || save.isPending}
          onClick={() => save.mutate({ body, note })}
        >
          Save draft
        </Button>
        <Button
          variant="primary"
          disabled={!draft || dirty || publish.isPending}
          title={dirty ? 'Save the draft first' : undefined}
          onClick={() => publish.mutate(note)}
        >
          Publish v{draft?.version ?? '—'}
        </Button>
        {(save.error ?? publish.error) && (
          <p className="text-sm text-danger">{(save.error ?? publish.error)?.message}</p>
        )}
      </div>
    </div>
  );
}
