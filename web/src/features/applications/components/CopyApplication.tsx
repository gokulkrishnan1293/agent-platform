import { useState } from 'react';

import { Button, CopyDialog } from '../../../ui';
import { useApplicationChange } from '../hooks/useApplications';
import type { Application } from '../types';

type Props = { application: Application; onCopied: (name: string) => void };

/** Copy: a new application drafted from this one's live version, then opened in Build. */
export function CopyApplication({ application, onCopied }: Props) {
  const [open, setOpen] = useState(false);
  const { copy } = useApplicationChange();
  const live = application.live_version;
  return (
    <>
      <Button onClick={() => setOpen(true)}>Copy</Button>
      {open && (
        <CopyDialog
          kind="application"
          source={application.name}
          description={application.description ?? ''}
          startsFrom={live ? `live version ${live}` : 'draft (nothing is live)'}
          notCopied="memory, runs and feedback"
          pending={copy.isPending}
          error={copy.error?.message ?? null}
          onClose={() => setOpen(false)}
          onCopy={(name, description) =>
            copy.mutate(
              { source: application.name, name, description },
              { onSuccess: (made) => onCopied(made.name) },
            )
          }
        />
      )}
    </>
  );
}
