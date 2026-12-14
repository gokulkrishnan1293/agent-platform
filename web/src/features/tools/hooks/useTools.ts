import { useQuery } from '@tanstack/react-query';

import { getTool, getTools } from '../api';

export function useTools() {
  return useQuery({ queryKey: ['tools'], queryFn: getTools });
}

export function useTool(name: string) {
  return useQuery({ queryKey: ['tools', name], queryFn: () => getTool(name), enabled: !!name });
}
