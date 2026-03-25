import type { Task } from "@/api/client";
import { Button } from "@/components/ui/button";
import StatusBadge from "./StatusBadge";
import { useCancelTask, useRetryTask } from "@/api/hooks";

export default function TaskTable({ tasks, queueId }: { tasks: Task[]; queueId: string }) {
  const cancelTask = useCancelTask(queueId);
  const retryTask = useRetryTask(queueId);

  if (!tasks.length) return null;

  const formatResult = (json: string | null) => {
    if (!json) return "-";
    try {
      const parsed = JSON.parse(json);
      return JSON.stringify(parsed, null, 2);
    } catch {
      return json;
    }
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-teal-100 bg-teal-50/60 text-left">
            <th className="p-3.5 font-semibold text-teal-800 text-xs uppercase tracking-wider">Type</th>
            <th className="p-3.5 font-semibold text-teal-800 text-xs uppercase tracking-wider">Status</th>
            <th className="p-3.5 font-semibold text-teal-800 text-xs uppercase tracking-wider">Payload</th>
            <th className="p-3.5 font-semibold text-teal-800 text-xs uppercase tracking-wider">Result / Error</th>
            <th className="p-3.5 font-semibold text-teal-800 text-xs uppercase tracking-wider">Created</th>
            <th className="p-3.5 font-semibold text-teal-800 text-xs uppercase tracking-wider">Actions</th>
          </tr>
        </thead>
        <tbody>
          {tasks.map((task) => (
            <tr key={task.id} className="border-b border-teal-50 hover:bg-teal-50/40 transition-colors">
              <td className="p-3.5">
                <span className="inline-flex items-center rounded-md bg-teal-50 px-2 py-1 font-mono text-xs font-medium text-teal-700 ring-1 ring-inset ring-teal-200">
                  {task.type}
                </span>
              </td>
              <td className="p-3.5">
                <StatusBadge status={task.status} />
              </td>
              <td className="p-3.5 max-w-48 truncate font-mono text-xs text-muted-foreground">
                {task.payload_json || "-"}
              </td>
              <td className="p-3.5 max-w-64">
                {task.error ? (
                  <span className="text-red-600 text-xs font-medium">{task.error}</span>
                ) : (
                  <pre className="text-xs text-muted-foreground whitespace-pre-wrap">{formatResult(task.result_json)}</pre>
                )}
              </td>
              <td className="p-3.5 text-muted-foreground text-xs">
                {new Date(task.created_at).toLocaleTimeString()}
              </td>
              <td className="p-3.5">
                <div className="flex gap-1">
                  {(task.status === "PENDING" || task.status === "RUNNING") && (
                    <Button
                      size="sm"
                      variant="ghost"
                      className="text-red-500 hover:text-red-700 hover:bg-red-50 h-8 text-xs"
                      onClick={() => cancelTask.mutate(task.id)}
                      disabled={cancelTask.isPending}
                    >
                      Cancel
                    </Button>
                  )}
                  {(task.status === "FAILED" || task.status === "CANCELLED") && (
                    <Button
                      size="sm"
                      variant="ghost"
                      className="text-teal-600 hover:text-teal-800 hover:bg-teal-50 h-8 text-xs"
                      onClick={() => retryTask.mutate(task.id)}
                      disabled={retryTask.isPending}
                    >
                      Retry
                    </Button>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
