import { useMutation, useQueryClient } from '@tanstack/react-query';

import { tryTool, uploadBlob } from '../api';

type TryArgs = { name: string; version: string; input: Record<string, unknown> };

/** Run a tool as a tool_test run; refreshes the catalog and the tool's recent calls. */
export function useTryTool() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({ name, version, input }: TryArgs) => tryTool(name, version, input),
    onSettled: () => client.invalidateQueries({ queryKey: ['tools'] }),
  });
}

export function useUploadBlob() {
  return useMutation({ mutationFn: uploadBlob });
}
