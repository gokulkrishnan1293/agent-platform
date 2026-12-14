import type { ToolVersion } from '../api';

export function VersionPicker(props: {
  versions: ToolVersion[];
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <select
      aria-label="Version"
      value={props.value}
      onChange={(event) => props.onChange(event.target.value)}
      className="rounded-md border border-line bg-surface px-2 py-1 font-mono text-xs"
    >
      {props.versions.map((v) => (
        <option key={v.version} value={v.version}>
          {v.version}
          {v.status === 'missing' ? ' (missing)' : ''}
        </option>
      ))}
    </select>
  );
}
