import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  copyAgent,
  createAgent,
  deprecateVersion,
  draftFromVersion,
  getAgent,
  getAgents,
  getAgentVersion,
  getModels,
} from '../api';

export function useAgents() {
  return useQuery({ queryKey: ['agents'], queryFn: getAgents });
}

export function useAgent(name: string) {
  return useQuery({ queryKey: ['agents', name], queryFn: () => getAgent(name) });
}

export function useAgentVersion(name: string, version: string | null) {
  return useQuery({
    queryKey: ['agents', name, 'versions', version],
    queryFn: () => getAgentVersion(name, version ?? ''),
    enabled: version !== null,
  });
}

export function useModels() {
  return useQuery({ queryKey: ['models'], queryFn: getModels, staleTime: 300_000 });
}

export function useCreateAgent() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({ name, description }: { name: string; description: string }) =>
      createAgent(name, description),
    onSuccess: () => client.invalidateQueries({ queryKey: ['agents'] }),
  });
}

export function useCopyAgent(source: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({ name, description }: { name: string; description: string }) =>
      copyAgent(source, name, description),
    onSuccess: () => client.invalidateQueries({ queryKey: ['agents'] }),
  });
}

/** Deprecate a version, or replace the draft with a copy of one. */
export function useVersionActions(name: string) {
  const client = useQueryClient();
  const refresh = () => client.invalidateQueries({ queryKey: ['agents', name] });
  return {
    deprecate: useMutation({ mutationFn: (v: string) => deprecateVersion(name, v), onSuccess: refresh }),
    restore: useMutation({ mutationFn: (v: string) => draftFromVersion(name, v), onSuccess: refresh }),
  };
}
