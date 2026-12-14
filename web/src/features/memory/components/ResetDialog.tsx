import { Button, Modal } from '../../../ui';
import { useMemoryChange } from '../hooks/useMemory';

/** Deletes every memory item of an agent's playground; runs and feedback stay. */
export function ResetDialog({ agent, onClose }: { agent: string; onClose: () => void }) {
  const { reset } = useMemoryChange({ agent });
  return (
    <Modal
      title="Reset playground memory?"
      onClose={onClose}
      footer={
        <>
          <Button onClick={onClose}>Cancel</Button>
          <Button
            variant="primary"
            disabled={reset.isPending}
            onClick={() => reset.mutate(undefined, { onSuccess: onClose })}
          >
            Delete all items
          </Button>
        </>
      }
    >
      <p className="text-sm">
        Deletes every memory item of {agent}&apos;s playground. Runs and their feedback stay.
      </p>
      {reset.error && (
        <p role="alert" className="mt-2 text-sm text-danger">
          {reset.error.message}
        </p>
      )}
    </Modal>
  );
}
