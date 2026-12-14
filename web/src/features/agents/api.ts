import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from '../../lib/api';
import type { AgentDefinition, JsonSchema } from '../../lib/contracts';
import type {
  AgentDetail,
  AgentSummary,
  AgentVersion,
  Draft,
  ModelList,
  PublishChanges,
  SchemaCheck,
} from './types';

const agent = (name: string) => `/agents/${encodeURIComponent(name)}`;

export const getAgents = () => apiGet<AgentSummary[]>('/agents');
export const createAgent = (name: string, description: string) =>
  apiPost<AgentSummary>('/agents', { name, description });
export const copyAgent = (source: string, name: string, description: string) =>
  apiPost<AgentSummary>(`${agent(source)}/copy`, { name, description });
export const renameAgent = (source: string, name: string) => apiPatch<AgentSummary>(agent(source), { name });
export const deleteAgent = (name: string) => apiDelete(agent(name));
export const getAgent = (name: string) => apiGet<AgentDetail>(agent(name));
export const getAgentVersion = (name: string, version: string) =>
  apiGet<AgentVersion>(`${agent(name)}/versions/${version}`);
export const deprecateVersion = (name: string, version: string) =>
  apiPost<AgentVersion>(`${agent(name)}/versions/${version}/deprecate`, {});

export const getDraft = (name: string) => apiGet<Draft>(`${agent(name)}/draft`);
export const saveDraft = (name: string, definition: AgentDefinition) =>
  apiPut<Draft>(`${agent(name)}/draft`, { definition });
export const draftFromVersion = (name: string, version: string) =>
  apiPost<Draft>(`${agent(name)}/draft/from-version`, { version });
export const getChanges = (name: string) => apiGet<PublishChanges>(`${agent(name)}/draft/changes`);
export const publishDraft = (name: string, version: string, note: string, ungated = false) =>
  apiPost<AgentVersion>(`${agent(name)}/draft/publish`, { version, note: note || null, ungated });

export const getModels = () => apiGet<ModelList>('/models');
export const checkSample = (jsonSchema: JsonSchema, instance: unknown) =>
  apiPost<SchemaCheck>('/schemas/validate', { json_schema: jsonSchema, instance });
