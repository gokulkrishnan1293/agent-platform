import { ApiError } from '../../../lib/api';

/** An API error and, when it carries them, its problems (`{path, message}` each). */
export function ErrorList({ error }: { error: Error }) {
  const details = error instanceof ApiError && Array.isArray(error.details) ? error.details : [];
  const problems = details as { path?: string; message?: string }[];
  return (
    <div role="alert" className="text-sm text-danger">
      <p>{error.message}</p>
      {problems.length > 1 && (
        <ul className="list-disc pl-5">
          {problems.map((p, i) => (
            <li key={i}>
              <span className="font-mono">{p.path}</span>: {p.message}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
