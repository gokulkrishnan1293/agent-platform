import { Play } from 'lucide-react';
import { useState } from 'react';

import { Button } from '../../../ui';
import { runBlocked } from '../run';
import type { Application } from '../types';
import { RunDialog } from './RunDialog';

/** Run: starts the live version as a consuming system would, then opens the run. */
export function RunApplication({ application }: { application: Application }) {
  const [open, setOpen] = useState(false);
  const blocked = runBlocked(application);
  return (
    <>
      <Button disabled={!!blocked} title={blocked ?? undefined} onClick={() => setOpen(true)}>
        <Play aria-hidden size={14} /> Run
      </Button>
      {open && application.live_version && (
        <RunDialog
          name={application.name}
          version={application.live_version}
          onClose={() => setOpen(false)}
        />
      )}
    </>
  );
}
