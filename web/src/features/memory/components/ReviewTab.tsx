import { useState } from 'react';
import { Button, Panel } from '../../../ui';
import { useCopyToSkill } from '../hooks/useCopyToSkill';
import { useMemoryList } from '../hooks/useMemory';
import { MemoryList } from './MemoryList';

/** Candidate lessons waiting for a reviewer: approve, retire, edit, or copy into a skill draft. */
export function ReviewTab({ agent, skills }: { agent: string; skills: string[] }) {
  const list = useMemoryList({ agent }, { status: 'candidate' });
  const copy = useCopyToSkill();
  const [copied, setCopied] = useState<string>();
  return (
    <Panel>
      <h3 className="font-semibold">Candidates to review</h3>
      <p className="mb-4 text-xs text-muted">
        Lessons promoted from repeated corrections, lessons the agent wrote during its runs, and lessons sent
        back for hurting more than helping. Approved ones are shown to the model.
      </p>
      {copy.error && (
        <p role="alert" className="mb-2 text-sm text-danger">
          {copy.error.message}
        </p>
      )}
      {copied && <p className="mb-2 text-sm text-accent-ink">{copied}</p>}
      {list.error && <p role="alert">{list.error.message}</p>}
      {list.data && (
        <MemoryList
          scope={{ agent }}
          items={list.data}
          empty="Nothing to review."
          extra={(item) =>
            skills.map((skill) => (
              <Button
                key={skill}
                disabled={copy.isPending}
                onClick={() =>
                  copy.mutate(
                    { skill, item },
                    { onSuccess: (v) => setCopied(`Added to ${skill} draft v${v.version}.`) },
                  )
                }
              >
                Copy into {skill} draft
              </Button>
            ))
          }
        />
      )}
    </Panel>
  );
}
