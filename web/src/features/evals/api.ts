import { apiDelete, apiGet, apiPost, apiPut, apiUpload } from '../../lib/api';
import type { Comparison, EvalCase, EvalRun, EvalSet, GateCheck, Json } from './types';

const agent = (name: string) => `/agents/${encodeURIComponent(name)}`;
export type CaseBody = { input: Json; expected: Json; tags: string[] };

export const getEvalSets = (name: string) => apiGet<EvalSet[]>(`${agent(name)}/eval-sets`);
export const createEvalSet = (name: string, body: { name: string; description: string }) =>
  apiPost<EvalSet>(`${agent(name)}/eval-sets`, body);
export const saveScoring = (id: string, scoring: Json) => apiPut<EvalSet>(`/eval-sets/${id}`, { scoring });

export const getCases = (setId: string) => apiGet<EvalCase[]>(`/eval-sets/${setId}/cases`);
export const addCase = (setId: string, body: CaseBody) =>
  apiPost<EvalCase[]>(`/eval-sets/${setId}/cases`, body);
export const uploadCases = (setId: string, file: File) =>
  apiUpload<EvalCase[]>(`/eval-sets/${setId}/cases`, file);
export const reviseCase = (id: string, body: CaseBody) => apiPut<EvalCase>(`/eval-cases/${id}`, body);
export const archiveCase = (id: string) => apiDelete(`/eval-cases/${id}`);
export const runToCase = (runId: string, body: { eval_set: string; expected: unknown; tags: string[] }) =>
  apiPost<EvalCase>(`/runs/${runId}/to-eval-case`, body);

export const getEvalRuns = (setId: string) => apiGet<EvalRun[]>(`/eval-sets/${setId}/eval-runs`);
export const getEvalRun = (id: string) => apiGet<EvalRun>(`/eval-runs/${id}`);
export const startEvalRun = (body: { eval_set: string; version: string; concurrency: number }) =>
  apiPost<{ eval_run_id: string }>('/eval-runs', body);
export const compareEvalRuns = (a: string, b: string) =>
  apiGet<Comparison>(`/eval-runs/compare?a=${a}&b=${b}`);
export const getGate = (name: string) => apiGet<GateCheck>(`${agent(name)}/gate`);
