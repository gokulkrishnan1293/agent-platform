import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  applicationFeedback,
  createApplication,
  getApplication,
  linkAgent,
  listApplications,
  updateApplication,
} from '../api';
import type { Application, LinkRequest } from '../types';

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

/** Creating, updating and linking refresh the applications and the agents (which list who pins them). */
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
  const link = useMutation({
    mutationFn: ({ name, agent, body }: { name: string; agent: string; body: LinkRequest }) =>
      linkAgent(name, agent, body),
    onSuccess: refresh,
  });
  return { create, update, link };
}
