import { Layers, TriangleAlert } from 'lucide-react';

// Decorative preview of up to seven output records. The headline carries the full count.
export function PaperStack({ count, status }: { count: number; status: string }) {
  const running = status === 'running';
  const Icon = status === 'failed' ? TriangleAlert : Layers;
  const size = Math.min(7, count + Number(running));
  if (!size)
    return (
      <div
        aria-hidden
        className={`grid size-16 place-items-center rounded-2xl ${status === 'failed' ? 'bg-danger-soft text-danger' : 'bg-soft text-muted'}`}
      >
        <Icon size={28} />
      </div>
    );
  return (
    <div aria-hidden className="flex max-w-full items-center justify-center py-2 pl-4 sm:pr-5">
      {Array.from({ length: size }, (_, i) => {
        const focus = i === size - 1;
        return (
          <div
            key={i}
            className={`relative -ml-4 h-16 w-11 rounded-md border p-1.5 font-mono text-[10px] shadow-md transition-transform sm:h-20 sm:w-14 sm:p-2 ${focus ? '-translate-y-2 rotate-6 border-accent bg-accent text-white' : 'border-accent/25 bg-accent-soft text-accent'}`}
          >
            {focus && running ? (
              <span className="motion-safe:animate-pulse">•••</span>
            ) : (
              String(i + 1).padStart(2, '0')
            )}
            <div className="mt-2 space-y-1 opacity-40">
              {[0, 1, 2, 3].map((n) => (
                <div key={n} className="h-0.5 bg-current last:w-2/3" />
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
