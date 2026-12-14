import { apiGet, apiPost, apiUpload } from '../../lib/api';
import type { JsonSchema } from './form/jsonSchema';

export type ToolMetrics = {
  calls_7d: number;
  p50_ms: number | null;
  error_rate: number | null;
  degraded: boolean;
};
export type ToolStatus = 'active' | 'deprecated' | 'missing';

export type CatalogItem = {
  name: string;
  description: string;
  latest_version: string;
  versions: string[];
  tags: string[];
  side_effects: 'none' | 'external';
  status: ToolStatus;
  code_changed: boolean;
  agents_using: number;
  metrics: ToolMetrics;
};

export type ToolVersion = {
  version: string;
  description: string;
  tags: string[];
  side_effects: 'none' | 'external';
  status: ToolStatus;
  input_schema: JsonSchema;
  output_schema: JsonSchema;
  code_hash: string;
  code_changed_at: string | null;
  synced_at: string;
  agents_using: string[];
};

export type RecentCall = {
  run_id: string;
  mode: string;
  version: string;
  status: 'ok' | 'error';
  ts: string;
  duration_ms: number | null;
  error: string | null;
};

export type ToolDetail = { name: string; versions: ToolVersion[]; recent_calls: RecentCall[] };

export type RunError = { code: string; message: string; details?: unknown };
export type TryResult = {
  run_id: string;
  status: 'succeeded' | 'failed';
  output: Record<string, unknown> | null;
  error: RunError | null;
  duration_ms: number;
};

export type BlobRef = { blob_id: string; sha256: string; mime: string; size: number };

export const getTools = () => apiGet<CatalogItem[]>('/tools');
export const getTool = (name: string) => apiGet<ToolDetail>(`/tools/${encodeURIComponent(name)}`);
export const tryTool = (name: string, version: string, input: Record<string, unknown>) =>
  apiPost<TryResult>(`/tools/${encodeURIComponent(name)}/${version}/test`, { input });
export const uploadBlob = (file: File) => apiUpload<BlobRef>('/blobs', file);
