import { ArrowRight, Layers } from 'lucide-react';
import { Link } from 'react-router-dom';
import { RunSpotlight } from './RunSpotlight';
import { useWorkspaceRuns } from './useWorkspaceRuns';

export function ApplicationActivity() {
  const { featured, empty, error } = useWorkspaceRuns(true, 'application');
  return (
    <>
      {featured && <RunSpotlight key={featured.id} summary={featured} />}
      <section className="flex flex-wrap items-center gap-4 rounded-2xl border border-line bg-surface p-6 shadow-sm">
        <span className="grid size-12 place-items-center rounded-xl bg-accent-soft text-accent">
          <Layers aria-hidden />
        </span>
        <div className="min-w-0">
          <h2 className="font-serif text-3xl">Applications</h2>
          <p className="mt-1 text-sm text-muted">Application setup arrives in slice 7.</p>
          {empty && <p className="text-sm text-muted">No application runs yet.</p>}
          {error && (
            <p role="alert" className="text-sm text-danger">
              {error.message}
            </p>
          )}
        </div>
        <Link
          className="ml-auto inline-flex items-center gap-2 text-sm font-medium text-accent hover:underline"
          to="/runs"
        >
          Run history <ArrowRight aria-hidden size={16} />
        </Link>
      </section>
    </>
  );
}
