import type { ToolVersion } from '../../tools';

const key = (v: string) => v.split('.').map(Number);
const newer = (a: string, b: string) => {
  const [x, y] = [key(a), key(b)];
  for (let i = 0; i < 3; i += 1) if ((x[i] ?? 0) !== (y[i] ?? 0)) return (x[i] ?? 0) > (y[i] ?? 0);
  return false;
};

/** The version a step's reference means: newest present `1.x.y` for `"1"`, or the exact semver. */
export function pickToolVersion(versions: ToolVersion[], requested: string): ToolVersion | undefined {
  const present = versions.filter((v) => v.status !== 'missing');
  if (requested.includes('.')) return present.find((v) => v.version === requested);
  const matching = present.filter((v) => v.version.split('.')[0] === requested);
  return matching.reduce<ToolVersion | undefined>(
    (best, v) => (!best || newer(v.version, best.version) ? v : best),
    undefined,
  );
}

/** Choices for a reference: each major (follows minor releases), then each exact version. */
export function versionChoices(versions: string[]): string[] {
  const majors = [...new Set(versions.map((v) => v.split('.')[0] ?? v))];
  return [...majors, ...versions];
}
