import { useMutation, useQueryClient } from '@tanstack/react-query';
import { getSkillVersions, saveSkillDraft } from '../../skills';
import type { MemoryItem } from '../types';

/** Append a lesson to a skill's draft (made from the newest version if there is none); it then goes
 * through the publish gate like any skill change. */
export function useCopyToSkill() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async ({ skill, item }: { skill: string; item: MemoryItem }) => {
      const versions = await getSkillVersions(skill);
      const base = versions.find((v) => v.status === 'draft') ?? versions[0];
      const body = (base?.body ?? '').trimEnd() + '\n\n- ' + item.text + '\n';
      return saveSkillDraft(skill, body, 'Lesson ' + item.id + ' from memory');
    },
    onSuccess: () => client.invalidateQueries({ queryKey: ['skills'] }),
  });
}
