import { useMemo } from 'react';

import type { ApplicationDefinition } from '../../../lib/contracts';
import { useWorkflowVersion } from '../hooks/useWorkflow';
import { type StepChange, stepChanges } from './stepChanges';

/** The draft's changes against the live version (empty with nothing live, or while it loads), and the same
 *  as a step → summary map for the canvas. */
export function useLiveChanges(name: string, live: string | null, draft: ApplicationDefinition) {
  const version = useWorkflowVersion(name, live);
  const liveDefinition = version.data?.definition;
  return useMemo(() => {
    const list: StepChange[] = liveDefinition ? stepChanges(draft, liveDefinition) : [];
    const byStep = Object.fromEntries(list.flatMap((c) => (c.step ? [[c.step, c.message]] : [])));
    return { list, byStep };
  }, [draft, liveDefinition]);
}
