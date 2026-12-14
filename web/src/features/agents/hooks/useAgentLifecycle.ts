import { useMutation, useQueryClient } from '@tanstack/react-query';

import { ApiError } from '../../../lib/api';
import { deleteAgent, renameAgent } from '../api';

/** Rename and delete; both refresh every agent query. */
export function useAgentLifecycle(name: string) {
  const client = useQueryClient();
  const refresh = () => client.invalidateQueries({ queryKey: ['agents'] });
  return {
    rename: useMutation({ mutationFn: (next: string) => renameAgent(name, next), onSuccess: refresh }),
    remove: useMutation({ mutationFn: () => deleteAgent(name), onSuccess: refresh }),
  };
}

/** The applications named by a `409 agent_in_use`, or null for any other outcome. */
export function blockingApplications(error: Error | null): string[] | null {
  if (!(error instanceof ApiError) || error.code !== 'agent_in_use') return null;
  return (error.details as { application: string }[]).map((d) => d.application);
}
