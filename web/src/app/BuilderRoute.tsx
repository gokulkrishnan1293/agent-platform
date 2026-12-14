import { lazy, Suspense } from 'react';
const BuilderPage = lazy(async () => ({ default: (await import('../features/builder')).BuilderPage }));
export function BuilderRoute() {
  return (
    <Suspense fallback={<p className="p-6">Loading builder…</p>}>
      <BuilderPage />
    </Suspense>
  );
}
