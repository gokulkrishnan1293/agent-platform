import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { createSkill, getSkillDiff, getSkills, getSkillVersions, publishSkill, saveSkillDraft } from '../api';

export function useSkills() {
  return useQuery({ queryKey: ['skills'], queryFn: getSkills });
}

export function useSkillVersions(name: string) {
  return useQuery({ queryKey: ['skills', name], queryFn: () => getSkillVersions(name) });
}

export function useSkillDiff(name: string, from: string, to: string) {
  return useQuery({
    queryKey: ['skills', name, 'diff', from, to],
    queryFn: () => getSkillDiff(name, from, to),
    enabled: from !== '' && to !== '' && from !== to,
  });
}

/** Save the draft body, publish it, or create a skill. Each refreshes the skills and agent drafts. */
export function useSkillActions(name: string) {
  const client = useQueryClient();
  const refresh = () => {
    void client.invalidateQueries({ queryKey: ['skills'] });
    void client.invalidateQueries({ queryKey: ['agents'] });
  };
  return {
    save: useMutation({
      mutationFn: ({ body, note }: { body: string; note: string }) => saveSkillDraft(name, body, note),
      onSuccess: refresh,
    }),
    publish: useMutation({ mutationFn: (note: string) => publishSkill(name, note), onSuccess: refresh }),
  };
}

export function useCreateSkill() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (s: { name: string; description: string; body: string }) =>
      createSkill(s.name, s.description, s.body),
    onSuccess: () => client.invalidateQueries({ queryKey: ['skills'] }),
  });
}
