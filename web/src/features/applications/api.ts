import { apiGet, apiPost, apiPut } from '../../lib/api';
import type { Application, ApplicationFeedback, LinkedAgent, LinkRequest } from './types';

const path = (name: string) => '/applications/' + encodeURIComponent(name);

export const listApplications = () => apiGet<Application[]>('/applications');
export const getApplication = (name: string) => apiGet<Application>(path(name));
export const createApplication = (body: { name: string; description?: string }) =>
  apiPost<Application>('/applications', body);
export const updateApplication = (
  name: string,
  body: { description?: string; status?: Application['status'] },
) => apiPut<Application>(path(name), body);
export const linkAgent = (name: string, agent: string, body: LinkRequest) =>
  apiPut<LinkedAgent>(path(name) + '/agents/' + encodeURIComponent(agent), body);
export const applicationFeedback = (name: string) => apiGet<ApplicationFeedback>(path(name) + '/feedback');
