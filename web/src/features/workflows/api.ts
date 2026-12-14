import { apiGet, apiPost, apiPut } from '../../lib/api';
import type { ApplicationDefinition } from '../../lib/contracts';
import type {
  PublishRequest,
  WorkflowChanges,
  WorkflowDraft,
  WorkflowVersion,
  WorkflowVersionDetail,
} from './types';

const path = (name: string) => '/applications/' + encodeURIComponent(name);

export const getWorkflowDraft = (name: string) => apiGet<WorkflowDraft>(path(name) + '/draft');
export const saveWorkflowDraft = (name: string, definition: ApplicationDefinition) =>
  apiPut<WorkflowDraft>(path(name) + '/draft', { definition });
export const workflowChanges = (name: string) => apiGet<WorkflowChanges>(path(name) + '/draft/changes');
export const publishWorkflow = (name: string, body: PublishRequest) =>
  apiPost<WorkflowVersionDetail>(path(name) + '/draft/publish', body);
export const draftFromVersion = (name: string, version: string) =>
  apiPost<WorkflowDraft>(path(name) + '/draft/from-version', { version });
export const workflowVersions = (name: string) => apiGet<WorkflowVersion[]>(path(name) + '/versions');
export const workflowVersion = (name: string, version: string) =>
  apiGet<WorkflowVersionDetail>(path(name) + '/versions/' + encodeURIComponent(version));
export const makeLive = (name: string, version: string) =>
  apiPost<WorkflowVersionDetail>(path(name) + '/versions/' + encodeURIComponent(version) + '/make-live', {});
