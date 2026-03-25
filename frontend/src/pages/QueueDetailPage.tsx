import { useParams, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import TaskForm from "@/components/TaskForm";
import TaskTable from "@/components/TaskTable";
import { useQueueTasks, useStartQueue, useRestartQueue } from "@/api/hooks";

export default function QueueDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: tasks, isLoading } = useQueueTasks(id!);
  const startQueue = useStartQueue(id!);
  const restartQueue = useRestartQueue(id!);

  const pendingCount = tasks?.filter((t) => t.status === "PENDING").length ?? 0;
  const restartableCount = tasks?.filter((t) => t.status !== "PENDING").length ?? 0;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div className="flex items-center gap-3">
          <Button
            variant="ghost"
            className="text-teal-700 hover:text-teal-900 hover:bg-teal-50"
            onClick={() => navigate("/")}
          >
            <svg className="mr-1 h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="15 18 9 12 15 6" />
            </svg>
            Back
          </Button>
          <h1 className="text-2xl font-bold text-teal-900">Queue Tasks</h1>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            className="border-amber-300 text-amber-700 hover:bg-amber-50 hover:text-amber-800"
            onClick={() => restartQueue.mutate(id!)}
            disabled={restartQueue.isPending || restartableCount === 0}
            title="Reset all FAILED and CANCELLED tasks to PENDING and dispatch them"
          >
            <svg className="mr-2 h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8" />
              <path d="M3 3v5h5" />
            </svg>
            {restartQueue.isPending ? "Restarting..." : `Restart (${restartableCount})`}
          </Button>
          <Button
            className="bg-teal-600 hover:bg-teal-700 text-white shadow-sm"
            onClick={() => startQueue.mutate(id!)}
            disabled={startQueue.isPending || pendingCount === 0}
            title="Dispatch all PENDING tasks to workers"
          >
            <svg className="mr-2 h-4 w-4" viewBox="0 0 24 24" fill="currentColor">
              <polygon points="5 3 19 12 5 21 5 3" />
            </svg>
            {startQueue.isPending ? "Starting..." : `Start (${pendingCount} pending)`}
          </Button>
        </div>
      </div>

      <div className="rounded-xl border border-teal-200 bg-gradient-to-br from-white to-teal-50/50 p-5 shadow-sm">
        <h2 className="text-sm font-medium text-teal-700 mb-3">Add New Task</h2>
        <TaskForm queueId={id!} />
      </div>

      {isLoading ? (
        <div className="text-center py-12 text-muted-foreground">Loading tasks...</div>
      ) : !tasks?.length ? (
        <div className="text-center py-16 rounded-xl border-2 border-dashed border-teal-200 bg-teal-50/30">
          <svg className="mx-auto h-10 w-10 text-teal-300 mb-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
            <polyline points="14 2 14 8 20 8" />
            <line x1="12" y1="18" x2="12" y2="12" />
            <line x1="9" y1="15" x2="15" y2="15" />
          </svg>
          <p className="text-muted-foreground text-sm">No tasks yet. Add tasks above, then click Start to process them.</p>
        </div>
      ) : (
        <div className="rounded-xl border border-teal-100 bg-white shadow-sm overflow-hidden">
          <TaskTable tasks={tasks} queueId={id!} />
        </div>
      )}
    </div>
  );
}
