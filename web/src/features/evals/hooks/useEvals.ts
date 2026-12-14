import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import * as api from '../api';
import type { EvalRun, Json } from '../types';

const live = (run?: EvalRun) => run?.status === 'running';

export const useEvalSets = (agent: string) =>
  useQuery({ queryKey: ['evals', agent, 'sets'], queryFn: () => api.getEvalSets(agent) });

export const useCases = (setId?: string) =>
  useQuery({
    queryKey: ['evals', 'cases', setId],
    queryFn: () => api.getCases(setId ?? ''),
    enabled: !!setId,
  });

/** Eval runs on a set; polls while any is still running. */
export const useEvalRuns = (setId?: string) =>
  useQuery({
    queryKey: ['evals', 'runs', setId],
    queryFn: () => api.getEvalRuns(setId ?? ''),
    enabled: !!setId,
    refetchInterval: (q) => (q.state.data?.some(live) ? 1500 : false),
  });

export const useEvalRun = (id?: string) =>
  useQuery({
    queryKey: ['evals', 'run', id],
    queryFn: () => api.getEvalRun(id ?? ''),
    enabled: !!id,
    refetchInterval: (q) => (live(q.state.data) ? 1500 : false),
  });

export const useComparison = (a?: string, b?: string) =>
  useQuery({
    queryKey: ['evals', 'compare', a, b],
    queryFn: () => api.compareEvalRuns(a ?? '', b ?? ''),
    enabled: !!a && !!b && a !== b,
  });

export const useGate = (agent: string) =>
  useQuery({ queryKey: ['agents', agent, 'gate'], queryFn: () => api.getGate(agent) });

/** Every change to a set, its cases or its runs refreshes the evals queries and the gate. */
export function useEvalActions(agent: string) {
  const client = useQueryClient();
  const onSuccess = () => {
    void client.invalidateQueries({ queryKey: ['evals'] });
    void client.invalidateQueries({ queryKey: ['agents', agent, 'gate'] });
  };
  return {
    createSet: useMutation({
      mutationFn: (b: { name: string; description: string }) => api.createEvalSet(agent, b),
      onSuccess,
    }),
    saveScoring: useMutation({
      mutationFn: (v: { id: string; scoring: Json }) => api.saveScoring(v.id, v.scoring),
      onSuccess,
    }),
    addCase: useMutation({
      mutationFn: (v: { setId: string; body: api.CaseBody }) => api.addCase(v.setId, v.body),
      onSuccess,
    }),
    upload: useMutation({
      mutationFn: (v: { setId: string; file: File }) => api.uploadCases(v.setId, v.file),
      onSuccess,
    }),
    revise: useMutation({
      mutationFn: (v: { id: string; body: api.CaseBody }) => api.reviseCase(v.id, v.body),
      onSuccess,
    }),
    archive: useMutation({ mutationFn: api.archiveCase, onSuccess }),
    start: useMutation({ mutationFn: api.startEvalRun, onSuccess }),
  };
}

/** The score of the draft's gating eval run, for an overview tile. */
export function useLatestScore(agent: string): number | undefined {
  const gate = useGate(agent);
  return useEvalRun(gate.data?.eval_run_id).data?.summary?.metrics.score;
}
