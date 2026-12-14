import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  applicationFeedback,
  copyApplication,
  deleteApplication,
  createApplication,
  getApplication,
  renameApplication,
  runApplication,
  listApplications,
  updateApplication,
} from '../api';
import type { Application } from '../types';

export function useApplications() {
  return useQuery({ queryKey: ['applications'], queryFn: listApplications });
}

export function useApplication(name: string) {
  return useQuery({ queryKey: ['applications', name], queryFn: () => getApplication(name), enabled: !!name });
}

export function useApplicationFeedback(name: string) {
  return useQuery({
    queryKey: ['applications', name, 'feedback'],
    queryFn: () => applicationFeedback(name),
    refetchInterval: 10_000,
  });
}

/** Creating, copying, updating, renaming and deleting refresh the applications and the agents (which list who pins them). */
export function useApplicationChange() {
  const client = useQueryClient();
  const refresh = () =>
    Promise.all([
      client.invalidateQueries({ queryKey: ['applications'] }),
      client.invalidateQueries({ queryKey: ['agents'] }),
    ]);
  const create = useMutation({ mutationFn: createApplication, onSuccess: refresh });
  const update = useMutation({
    mutationFn: ({ name, ...body }: { name: string; description?: string; status?: Application['status'] }) =>
      updateApplication(name, body),
    onSuccess: refresh,
  });
  const copy = useMutation({
    mutationFn: ({ source, ...body }: { source: string; name: string; description: string }) =>
      copyApplication(source, body),
    onSuccess: refresh,
  });
  const rename = useMutation({
    mutationFn: ({ source, name }: { source: string; name: string }) => renameApplication(source, name),
    onSuccess: refresh,
  });
  const remove = useMutation({ mutationFn: deleteApplication, onSuccess: refresh });
  const run = useMutation({
    mutationFn: ({ name, ...body }: { name: string; input: unknown; case_key: string }) =>
      runApplication(name, body),
    onSuccess: () => client.invalidateQueries({ queryKey: ['runs'] }),
  });
  return { create, update, copy, rename, remove, run };
}
