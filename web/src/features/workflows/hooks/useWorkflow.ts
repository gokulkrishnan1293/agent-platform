import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import type { ApplicationDefinition } from '../../../lib/contracts';
import { useAutosaveDraft } from '../../agents';
import {
  draftFromVersion,
  getWorkflowDraft,
  makeLive,
  publishWorkflow,
  saveWorkflowDraft,
  workflowChanges,
  workflowVersion,
  workflowVersions,
} from '../api';
import type { PublishRequest } from '../types';

/** Saving, publishing and making live change what the application view shows: refresh it. */
function useRefresh() {
  const client = useQueryClient();
  return () => client.invalidateQueries({ queryKey: ['applications'] });
}

export function useWorkflowEditor(name: string) {
  const refresh = useRefresh();
  return useAutosaveDraft<ApplicationDefinition>({
    queryKey: ['applications', name, 'draft'],
    load: () => getWorkflowDraft(name),
    save: (next) => saveWorkflowDraft(name, next),
    onSaved: () => void refresh(),
  });
}

export const useWorkflowChanges = (name: string) =>
  useQuery({ queryKey: ['applications', name, 'changes'], queryFn: () => workflowChanges(name) });

export const useWorkflowVersions = (name: string) =>
  useQuery({ queryKey: ['applications', name, 'versions'], queryFn: () => workflowVersions(name) });

export const useWorkflowVersion = (name: string, version: string | null) =>
  useQuery({
    queryKey: ['applications', name, 'versions', version],
    queryFn: () => workflowVersion(name, version ?? ''),
    enabled: !!version,
  });

export function useWorkflowActions(name: string) {
  const refresh = useRefresh();
  const publish = useMutation({
    mutationFn: (body: PublishRequest) => publishWorkflow(name, body),
    onSuccess: refresh,
  });
  const live = useMutation({ mutationFn: (version: string) => makeLive(name, version), onSuccess: refresh });
  const restore = useMutation({ mutationFn: (version: string) => draftFromVersion(name, version) });
  return { publish, live, restore };
}
