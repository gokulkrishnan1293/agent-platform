import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { Button, CopyDialog } from '../../../ui';
import { useCopyAgent } from '../hooks/useAgents';
import type { AgentDetail } from '../types';

/** Copy: a new agent drafted from this one's newest version, then opened in the builder. */
export function CopyAgent({ agent }: { agent: AgentDetail }) {
  const [open, setOpen] = useState(false);
  const copy = useCopyAgent(agent.name);
  const navigate = useNavigate();
  const newest = agent.published.find((v) => v.status === 'published');
  return (
    <>
      <Button onClick={() => setOpen(true)}>Copy</Button>
      {open && (
        <CopyDialog
          kind="agent"
          source={agent.name}
          description={agent.description}
          startsFrom={newest ? `version ${newest.version}` : 'draft (nothing is published)'}
          notCopied="eval sets and the eval gate, memory, runs and feedback"
          pending={copy.isPending}
          error={copy.error?.message ?? null}
          onClose={() => setOpen(false)}
          onCopy={(name, description) =>
            copy.mutate({ name, description }, { onSuccess: (made) => navigate(`/agents/${made.name}`) })
          }
        />
      )}
    </>
  );
}
