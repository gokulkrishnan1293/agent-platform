import type { SkillRef } from '../../../lib/contracts';
import { Field, INPUT_CLASS } from '../../../ui';
import { useSkills } from '../../skills';

type Props = { value: SkillRef; onChange: (ref: SkillRef) => void };

/** A skill and an exact version: a published number, or the draft while the agent is a draft. */
export function SkillPicker({ value, onChange }: Props) {
  const skills = useSkills();
  const all = skills.data ?? [];
  const current = all.find((s) => s.name === value.name);
  const published = (current?.versions ?? []).filter((v) => v !== current?.draft_version);
  const pickSkill = (name: string) => {
    const skill = all.find((s) => s.name === name);
    onChange({ name, version: skill?.latest_version ?? 'draft' });
  };
  return (
    <div className="grid grid-cols-[1fr_7rem] gap-2">
      <Field label="Skill" htmlFor="step-skill" hint="Write and publish skills in the Skill tab.">
        <select
          id="step-skill"
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={value.name}
          onChange={(e) => pickSkill(e.target.value)}
        >
          <option value="">Pick a skill…</option>
          {value.name && !current && <option value={value.name}>{value.name} (not found)</option>}
          {all.map((s) => (
            <option key={s.name} value={s.name}>
              {s.name}
            </option>
          ))}
        </select>
      </Field>
      <Field label="Version" htmlFor="step-skill-version">
        <select
          id="step-skill-version"
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={String(value.version)}
          onChange={(e) =>
            onChange({ ...value, version: e.target.value === 'draft' ? 'draft' : Number(e.target.value) })
          }
        >
          {[...published].reverse().map((v) => (
            <option key={v} value={String(v)}>
              v{v}
            </option>
          ))}
          <option value="draft">draft</option>
          {typeof value.version === 'number' && !published.includes(value.version) && (
            <option value={String(value.version)}>v{value.version} (not found)</option>
          )}
        </select>
      </Field>
    </div>
  );
}
