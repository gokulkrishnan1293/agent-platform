import { formatScore } from '../score';

type Props = { metrics: Record<string, number>; minimums?: Record<string, number | null> };

/** One bar per metric, 0 to 1, with the gate's minimum marked when there is one. */
export function MetricBars({ metrics, minimums = {} }: Props) {
  const names = Object.keys(metrics).sort((a, b) =>
    a === 'score' ? -1 : b === 'score' ? 1 : a.localeCompare(b),
  );
  return (
    <ul className="flex flex-col gap-2">
      {names.map((name) => {
        const value = metrics[name] ?? 0;
        const minimum = minimums[name];
        const below = minimum != null && value < minimum;
        return (
          <li key={name} className="grid grid-cols-[10rem_1fr_3rem] items-center gap-3 text-xs">
            <span className="truncate font-mono text-ink-2" title={name}>
              {name}
            </span>
            <span className="relative h-2 rounded-full bg-soft">
              <span
                className={`absolute inset-y-0 left-0 rounded-full ${below ? 'bg-danger' : 'bg-accent'}`}
                style={{ width: `${Math.min(value, 1) * 100}%` }}
              />
              {minimum != null && (
                <span
                  title={`Gate ${formatScore(minimum)}`}
                  className="absolute -inset-y-1 w-0.5 bg-ink"
                  style={{ left: `${Math.min(minimum, 1) * 100}%` }}
                />
              )}
            </span>
            <span className={`text-right font-mono ${below ? 'text-danger' : ''}`}>{formatScore(value)}</span>
          </li>
        );
      })}
    </ul>
  );
}
