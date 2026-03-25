import QueueForm from "@/components/QueueForm";
import QueueList from "@/components/QueueList";
import { Button } from "@/components/ui/button";
import { useLoadExampleData, useQueues } from "@/api/hooks";

export default function DashboardPage() {
  const loadExample = useLoadExampleData();
  const { data: queues } = useQueues();
  const isEmpty = !queues?.length;

  return (
    <div className="space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-teal-900 mb-1">Queues</h1>
          <p className="text-muted-foreground text-sm">
            Manage your task queues. Click a queue to view and add tasks.
          </p>
        </div>
        <Button
          variant="outline"
          className="border-teal-300 text-teal-700 hover:bg-teal-50 hover:text-teal-800 self-start sm:self-auto"
          onClick={() => loadExample.mutate()}
          disabled={loadExample.isPending}
        >
          {loadExample.isPending ? (
            <>
              <svg className="mr-2 h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 2v4m0 12v4m-7.07-3.93l2.83-2.83m8.48-8.48l2.83-2.83M2 12h4m12 0h4m-3.93 7.07l-2.83-2.83M7.76 7.76L4.93 4.93" />
              </svg>
              Loading...
            </>
          ) : (
            <>
              <svg className="mr-2 h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
              Load Example Data
            </>
          )}
        </Button>
      </div>

      <div className="rounded-xl border border-teal-200 bg-gradient-to-br from-white to-teal-50/50 p-5 shadow-sm">
        <QueueForm />
      </div>

      {isEmpty ? (
        <div className="text-center py-16 rounded-xl border-2 border-dashed border-teal-200 bg-teal-50/30">
          <svg className="mx-auto h-12 w-12 text-teal-300 mb-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <rect x="2" y="2" width="8" height="8" rx="1" />
            <rect x="14" y="2" width="8" height="8" rx="1" />
            <rect x="2" y="14" width="8" height="8" rx="1" />
            <rect x="14" y="14" width="8" height="8" rx="1" />
          </svg>
          <p className="text-muted-foreground text-sm">
            No queues yet. Create one above or load example data to get started.
          </p>
        </div>
      ) : (
        <QueueList />
      )}
    </div>
  );
}
