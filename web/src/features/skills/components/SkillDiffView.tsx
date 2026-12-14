import { useSkillDiff } from '../hooks/useSkills';

const LINE = {
  same: 'text-ink-2',
  added: 'bg-accent-soft text-accent-ink',
  removed: 'bg-danger-soft text-danger',
  hunk: 'text-link',
} as const;
const MARK = { same: ' ', added: '+', removed: '−', hunk: '' } as const;

export function SkillDiffView({ name, from, to }: { name: string; from: string; to: string }) {
  const diff = useSkillDiff(name, from, to);
  if (from === to) return <p className="text-xs text-muted">Pick two different versions.</p>;
  if (diff.isError) return <p className="text-sm text-danger">{diff.error.message}</p>;
  if (!diff.data) return null;
  if (diff.data.lines.length === 0) return <p className="text-xs text-muted">No differences.</p>;
  return (
    <pre
      aria-label="Skill diff"
      className="max-h-96 overflow-auto rounded-lg border border-line-2 bg-card py-2 font-mono text-xs"
    >
      {diff.data.lines.map((line, index) => (
        <div key={index} className={`px-3 ${LINE[line.kind]}`}>
          {MARK[line.kind]} {line.text}
        </div>
      ))}
    </pre>
  );
}
