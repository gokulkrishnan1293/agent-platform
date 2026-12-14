import { useMutation } from '@tanstack/react-query';
import { Button, Pill, StatusDot } from '../../ui';
import { cancelRun, live, type Run } from './api';
export function RunStatus({ status }: { status: string }) {
  return (
    <Pill
      tone={
        status === 'succeeded' || status === 'running'
          ? 'good'
          : status === 'failed'
            ? 'bad'
            : status === 'queued'
              ? 'warn'
              : 'neutral'
      }
    >
      {status === 'running' && <StatusDot tone="good" live />}
      <span className="capitalize">{status}</span>
    </Pill>
  );
}
export function Cancel({ run }: { run: Run }) {
  const cancel = useMutation({ mutationFn: () => cancelRun(run.id) });
  return live(run) ? (
    <>
      <Button disabled={cancel.isPending || cancel.isSuccess} onClick={() => cancel.mutate()}>
        {cancel.isSuccess ? 'Cancelling…' : 'Cancel run'}
      </Button>
      {cancel.error && <span role="alert">{cancel.error.message}</span>}
    </>
  ) : null;
}
