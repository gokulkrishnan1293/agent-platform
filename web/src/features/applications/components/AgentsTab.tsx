import { useState } from 'react';
import { Button, Panel } from '../../../ui';
import { useAgents } from '../../agents';
import type { Application, LinkedAgent } from '../types';
import { LinkCard } from './LinkCard';
import { LinkDialog } from './LinkDialog';

/** Linked agents run independently: no pipeline between them in phase 1. */
export function AgentsTab({ application }: { application: Application }) {
  const agents = useAgents();
  const latest = Object.fromEntries((agents.data ?? []).map((a) => [a.name, a.latest_version]));
  const [editing, setEditing] = useState<LinkedAgent | 'new'>();
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-muted">
          Each linked agent runs its pinned version with this application&apos;s own memory.
        </p>
        <Button variant="primary" onClick={() => setEditing('new')}>
          Link agent
        </Button>
      </div>
      {application.agents.length === 0 && (
        <Panel>
          <p className="text-sm text-muted">No agents linked yet. Link a published agent to run it here.</p>
        </Panel>
      )}
      {application.agents.map((link) => (
        <LinkCard key={link.agent} link={link} latest={latest[link.agent]} onEdit={() => setEditing(link)} />
      ))}
      {editing && (
        <LinkDialog
          application={application.name}
          current={editing === 'new' ? undefined : editing}
          onClose={() => setEditing(undefined)}
        />
      )}
    </div>
  );
}
