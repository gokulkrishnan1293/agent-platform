import { apiGet, apiPost, apiPut } from '../../lib/api';

export type SkillSummary = {
  name: string;
  description: string;
  owner: string;
  created_at: string;
  latest_version: number | null;
  draft_version: number | null;
  versions: number[];
};

export type SkillVersion = {
  skill: string;
  version: number;
  status: 'draft' | 'published';
  body: string;
  sha256: string;
  note: string | null;
  created_by: string;
  created_at: string;
  published_at: string | null;
  used_by: string[];
};

export type DiffLine = { kind: 'same' | 'added' | 'removed' | 'hunk'; text: string };
export type SkillDiff = { from_version: number; to_version: number; lines: DiffLine[] };

const skill = (name: string) => `/skills/${encodeURIComponent(name)}`;

export const getSkills = () => apiGet<SkillSummary[]>('/skills');
export const createSkill = (name: string, description: string, body: string) =>
  apiPost<SkillSummary>('/skills', { name, description, body });
export const getSkillVersions = (name: string) => apiGet<SkillVersion[]>(`${skill(name)}/versions`);
export const saveSkillDraft = (name: string, body: string, note: string) =>
  apiPut<SkillVersion>(`${skill(name)}/draft`, { body, note: note || null });
export const publishSkill = (name: string, note: string) =>
  apiPost<SkillVersion>(`${skill(name)}/draft/publish`, { note: note || null });
export const getSkillDiff = (name: string, from: string, to: string) =>
  apiGet<SkillDiff>(`${skill(name)}/diff?from=${from}&to=${to}`);
