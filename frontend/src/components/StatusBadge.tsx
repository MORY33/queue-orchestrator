import { Badge } from "@/components/ui/badge";
import type { Task } from "@/api/client";

const STATUS_CONFIG: Record<Task["status"], { label: string; className: string }> = {
  PENDING: { label: "Pending", className: "bg-amber-50 text-amber-700 border-amber-200" },
  RUNNING: { label: "Running", className: "bg-teal-50 text-teal-700 border-teal-200" },
  COMPLETED: { label: "Completed", className: "bg-emerald-50 text-emerald-700 border-emerald-200" },
  FAILED: { label: "Failed", className: "bg-red-50 text-red-700 border-red-200" },
  CANCELLED: { label: "Cancelled", className: "bg-gray-50 text-gray-600 border-gray-200" },
};

export default function StatusBadge({ status }: { status: Task["status"] }) {
  const config = STATUS_CONFIG[status];
  return (
    <Badge variant="outline" className={config.className}>
      {status === "RUNNING" && <span className="mr-1.5 h-1.5 w-1.5 animate-pulse rounded-full bg-teal-500" />}
      {config.label}
    </Badge>
  );
}
