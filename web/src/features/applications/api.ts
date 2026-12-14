import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from '../../lib/api';
import type { Application, ApplicationFeedback } from './types';

const path = (name: string) => '/applications/' + encodeURIComponent(name);

export const listApplications = () => apiGet<Application[]>('/applications');
export const getApplication = (name: string) => apiGet<Application>(path(name));
export const createApplication = (body: { name: string; description?: string }) =>
  apiPost<Application>('/applications', body);
export const copyApplication = (source: string, body: { name: string; description: string }) =>
  apiPost<Application>(path(source) + '/copy', body);
export const renameApplication = (source: string, name: string) =>
  apiPatch<Application>(path(source), { name });
export const runApplication = (name: string, body: { input: unknown; case_key: string }) =>
  apiPost<{ run_id: string; application_version: string }>(path(name) + '/runs', body);
export const deleteApplication = (name: string) => apiDelete(path(name));
export const updateApplication = (
  name: string,
  body: { description?: string; status?: Application['status'] },
) => apiPut<Application>(path(name), body);
export const applicationFeedback = (name: string) => apiGet<ApplicationFeedback>(path(name) + '/feedback');
