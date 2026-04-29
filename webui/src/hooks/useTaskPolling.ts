import { useQuery } from '@tanstack/react-query';
import { getTaskStatus } from '../api/generation';
import type { TaskStatusResponse } from '../types';

export function useTaskPolling(taskId: string, enabled = true) {
  return useQuery<TaskStatusResponse>({
    queryKey: ['task', taskId],
    queryFn: () => getTaskStatus(taskId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status === 'completed' || status === 'failed') {
        return false;
      }
      return 2000;
    },
    enabled,
  });
}
