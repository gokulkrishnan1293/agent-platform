import type { ReactNode } from 'react';
import { useState } from 'react';
import type { MemoryScope } from '../api';
import { useMemoryChange } from '../hooks/useMemory';
import type { MemoryItem } from '../types';
import { MemoryCard } from './MemoryCard';
import { TextDialog } from './TextDialog';

type Props = {
  scope: MemoryScope;
  items: MemoryItem[];
  empty: string;
  extra?: (item: MemoryItem) => ReactNode;
};

/** Memory cards with approve, retire and edit wired to the API. */
export function MemoryList({ scope, items, empty, extra }: Props) {
  const { review, edit } = useMemoryChange(scope);
  const [editing, setEditing] = useState<MemoryItem>();
  const failure = review.error ?? edit.error;
  if (!items.length) return <p className="py-6 text-center text-sm text-muted">{empty}</p>;
  return (
    <div className="space-y-3">
      {failure && (
        <p role="alert" className="text-sm text-danger">
          {failure.message}
        </p>
      )}
      {items.map((item) => (
        <MemoryCard
          key={item.id}
          item={item}
          busy={review.isPending || edit.isPending}
          onReview={(action) => review.mutate({ id: item.id, action })}
          onEdit={() => setEditing(item)}
          onUseWording={(text) => edit.mutate({ id: item.id, text })}
          extra={extra?.(item)}
        />
      ))}
      {editing && (
        <TextDialog
          title={'Edit ' + editing.kind}
          initial={editing.text}
          busy={edit.isPending}
          error={edit.error?.message}
          onClose={() => setEditing(undefined)}
          onSave={(text) => edit.mutate({ id: editing.id, text }, { onSuccess: () => setEditing(undefined) })}
        />
      )}
    </div>
  );
}
