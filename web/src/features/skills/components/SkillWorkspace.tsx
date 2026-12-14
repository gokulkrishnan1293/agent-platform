import { useSkillVersions } from '../hooks/useSkills';
import { SkillEditor } from './SkillEditor';
import { SkillHistory } from './SkillHistory';

/** One skill: its draft editor, then its versions and diffs. */
export function SkillWorkspace({ name }: { name: string }) {
  const versions = useSkillVersions(name);
  if (versions.isPending) return <p className="text-sm text-muted">Loading {name}…</p>;
  if (versions.isError) return <p className="text-sm text-danger">{versions.error.message}</p>;
  const draft = versions.data.find((v) => v.status === 'draft');
  const published = versions.data.find((v) => v.status === 'published');
  return (
    <div className="flex flex-col gap-6">
      <h3 className="font-mono text-lg break-all">{name}</h3>
      <SkillEditor
        key={`${name}-${draft?.version ?? 'none'}`}
        name={name}
        draft={draft}
        basis={published?.body ?? ''}
      />
      <SkillHistory key={versions.data.length} name={name} versions={versions.data} />
    </div>
  );
}
