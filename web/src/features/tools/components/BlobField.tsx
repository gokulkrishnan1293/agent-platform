import type { BlobRef } from '../api';
import type { FieldValue } from '../form/toInput';
import { useUploadBlob } from '../hooks/useTryTool';

type Props = { id: string; value: FieldValue; onChange: (value: FieldValue) => void };

/** A file picker that uploads through POST /blobs and holds the blob reference as the field's value. */
export function BlobField({ id, value, onChange }: Props) {
  const upload = useUploadBlob();
  const ref = value && typeof value === 'object' ? (value as BlobRef) : undefined;
  const pick = (file: File | undefined) => {
    if (!file) return onChange(undefined);
    upload.mutate(file, { onSuccess: (blob) => onChange(blob) });
  };
  return (
    <div className="flex flex-col gap-1 text-sm">
      <input id={id} type="file" onChange={(e) => pick(e.target.files?.[0])} className="text-sm" />
      {upload.isPending && <span className="text-xs text-muted">Uploading…</span>}
      {upload.isError && <span className="text-xs text-danger">{upload.error.message}</span>}
      {ref && !upload.isPending && (
        <span className="font-mono text-xs text-ink-2">
          {ref.blob_id} · sha256 {ref.sha256.slice(0, 12)}…
        </span>
      )}
    </div>
  );
}
