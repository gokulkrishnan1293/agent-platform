import { formatMs } from '../../../lib/format';
import { CodeBlock, Pill } from '../../../ui';
import type { TryResult as Result } from '../api';

/** The outcome of a Try it run: status, run id, then the output or the error. */
export function TryResult({ result }: { result: Result }) {
  const ok = result.status === 'succeeded';
  return (
    <div aria-live="polite" className="flex flex-col gap-2 border-t border-line-2 pt-4">
      <div className="flex flex-wrap items-center gap-3 text-xs">
        <Pill tone={ok ? 'good' : 'bad'}>{result.status}</Pill>
        <span className="font-mono">{formatMs(result.duration_ms)}</span>
        <span className="font-mono text-muted">{result.run_id}</span>
      </div>
      {ok && <CodeBlock value={result.output} label="Output" />}
      {result.error && (
        <>
          <p className="text-sm text-danger">
            <span className="font-mono">{result.error.code}</span>: {result.error.message}
          </p>
          {result.error.details !== undefined && (
            <CodeBlock value={result.error.details} label="Error details" />
          )}
        </>
      )}
    </div>
  );
}
