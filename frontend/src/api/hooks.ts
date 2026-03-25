import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { queuesApi, tasksApi, loadExampleData } from "./client";

export function useQueues() {
  return useQuery({ queryKey: ["queues"], queryFn: queuesApi.list });
}

export function useQueueTasks(queueId: string) {
  return useQuery({
    queryKey: ["queues", queueId, "tasks"],
    queryFn: () => queuesApi.getTasks(queueId),
    enabled: !!queueId,
  });
}

export function useCreateQueue() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (name: string) => queuesApi.create(name),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues"] }),
  });
}

export function useUpdateQueue() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, name }: { id: string; name: string }) => queuesApi.update(id, name),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues"] }),
  });
}

export function useDeleteQueue() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => queuesApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues"] }),
  });
}

export function useCreateTask(queueId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ type, payload }: { type: string; payload?: Record<string, unknown> }) =>
      queuesApi.createTask(queueId, type, payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues", queueId, "tasks"] }),
  });
}

export function useCancelTask(queueId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (taskId: string) => tasksApi.cancel(taskId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues", queueId, "tasks"] }),
  });
}

export function useRetryTask(queueId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (taskId: string) => tasksApi.retry(taskId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues", queueId, "tasks"] }),
  });
}

export function useStartQueue(queueId?: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => queuesApi.start(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["queues"] });
      if (queueId) qc.invalidateQueries({ queryKey: ["queues", queueId, "tasks"] });
    },
  });
}

export function useRestartQueue(queueId?: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => queuesApi.restart(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["queues"] });
      if (queueId) qc.invalidateQueries({ queryKey: ["queues", queueId, "tasks"] });
    },
  });
}

export function useLoadExampleData() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: loadExampleData,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queues"] }),
  });
}
