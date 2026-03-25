import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useQueues, useDeleteQueue, useUpdateQueue } from "@/api/hooks";
import { useConfirm } from "./ConfirmDialog";

export default function QueueList() {
  const { data: queues, isLoading } = useQueues();
  const deleteQueue = useDeleteQueue();
  const updateQueue = useUpdateQueue();
  const navigate = useNavigate();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState("");
  const { confirm, dialog } = useConfirm();

  if (isLoading) return <div className="text-muted-foreground text-center py-8">Loading queues...</div>;
  if (!queues?.length) return null;

  const startEdit = (id: string, name: string) => {
    setEditingId(id);
    setEditName(name);
  };

  const saveEdit = (id: string) => {
    if (editName.trim()) {
      updateQueue.mutate({ id, name: editName.trim() });
    }
    setEditingId(null);
  };

  const handleDelete = async (id: string, name: string) => {
    const ok = await confirm({
      title: "Delete Queue",
      description: `Are you sure you want to delete "${name}" and all its tasks? This action cannot be undone.`,
      confirmLabel: "Delete",
      variant: "destructive",
    });
    if (ok) deleteQueue.mutate(id);
  };

  return (
    <>
      {dialog}
      <div className="grid gap-3">
        {queues.map((q) => (
          <div
            key={q.id}
            className="group cursor-pointer rounded-xl border border-teal-100 bg-white p-4 shadow-sm transition-all hover:shadow-md hover:border-teal-300 hover:-translate-y-0.5"
            onClick={() => navigate(`/queues/${q.id}`)}
          >
            <div className="flex items-center justify-between">
              <div className="flex-1 min-w-0">
                {editingId === q.id ? (
                  <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
                    <Input
                      value={editName}
                      onChange={(e) => setEditName(e.target.value)}
                      onKeyDown={(e) => e.key === "Enter" && saveEdit(q.id)}
                      className="max-w-xs focus-visible:ring-teal-400"
                      autoFocus
                    />
                    <Button size="sm" className="bg-teal-600 hover:bg-teal-700" onClick={() => saveEdit(q.id)}>Save</Button>
                    <Button size="sm" variant="ghost" onClick={() => setEditingId(null)}>Cancel</Button>
                  </div>
                ) : (
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-teal-100 text-teal-700">
                      <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <line x1="8" y1="6" x2="21" y2="6" /><line x1="8" y1="12" x2="21" y2="12" /><line x1="8" y1="18" x2="21" y2="18" />
                        <line x1="3" y1="6" x2="3.01" y2="6" /><line x1="3" y1="12" x2="3.01" y2="12" /><line x1="3" y1="18" x2="3.01" y2="18" />
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-semibold text-teal-900 group-hover:text-teal-700 transition-colors">{q.name}</h3>
                      <p className="text-xs text-muted-foreground mt-0.5">
                        <span className="inline-flex items-center gap-1">
                          <span className="font-medium text-teal-600">{q.task_count}</span> task{q.task_count !== 1 ? "s" : ""}
                        </span>
                        <span className="mx-1.5 text-teal-300">|</span>
                        {new Date(q.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                )}
              </div>
              {editingId !== q.id && (
                <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity" onClick={(e) => e.stopPropagation()}>
                  <Button size="sm" variant="ghost" className="text-teal-600 hover:text-teal-800 hover:bg-teal-50" onClick={() => startEdit(q.id, q.name)}>
                    Edit
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    className="text-red-500 hover:text-red-700 hover:bg-red-50"
                    onClick={() => handleDelete(q.id, q.name)}
                  >
                    Delete
                  </Button>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}
