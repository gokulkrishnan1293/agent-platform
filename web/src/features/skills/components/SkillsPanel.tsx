import { useState } from 'react';

import { useSkills } from '../hooks/useSkills';
import { NewSkillForm } from './NewSkillForm';
import { SkillWorkspace } from './SkillWorkspace';

/** The builder's Skill tab: skills this agent uses first, then the rest; one open in the workspace. */
export function SkillsPanel({ used }: { used: string[] }) {
  const skills = useSkills();
  const [open, setOpen] = useState<string | undefined>(used[0]);
  const all = skills.data ?? [];
  const ordered = [...all].sort((a, b) => Number(used.includes(b.name)) - Number(used.includes(a.name)));
  const current = open ?? ordered[0]?.name;
  return (
    <div className="grid items-start gap-5 md:grid-cols-[16rem_minmax(0,1fr)]">
      <aside className="flex min-w-0 flex-col gap-3 rounded-2xl border border-line bg-surface p-4 shadow-sm">
        <h3 className="font-serif text-2xl">Skills</h3>
        <ul aria-label="Skills" className="flex flex-col gap-1">
          {ordered.map((skill) => (
            <li key={skill.name}>
              <button
                type="button"
                aria-current={skill.name === current ? 'true' : undefined}
                onClick={() => setOpen(skill.name)}
                className={`w-full rounded-md px-2.5 py-1.5 text-left ${skill.name === current ? 'bg-accent-soft text-accent-ink' : 'hover:bg-soft'}`}
              >
                <span className="block truncate font-mono text-sm">{skill.name}</span>
                <span className="text-xs text-muted">
                  {skill.latest_version ? `v${skill.latest_version}` : 'unpublished'}
                  {skill.draft_version ? ` · draft v${skill.draft_version}` : ''}
                  {used.includes(skill.name) ? ' · used here' : ''}
                </span>
              </button>
            </li>
          ))}
        </ul>
        {skills.isSuccess && all.length === 0 && <p className="text-sm text-muted">No skills yet.</p>}
        <NewSkillForm onCreated={setOpen} />
      </aside>
      {current && (
        <section className="min-w-0 rounded-2xl border border-line bg-surface p-5 shadow-sm">
          <SkillWorkspace name={current} />
        </section>
      )}
    </div>
  );
}
