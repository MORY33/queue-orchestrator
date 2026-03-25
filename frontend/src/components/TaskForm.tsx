import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useCreateTask } from "@/api/hooks";

const TASK_TYPES = [
  { value: "wait", label: "Wait", fields: [{ key: "seconds", label: "Seconds", type: "number", default: "5" }] },
  { value: "echo", label: "Echo", fields: [{ key: "message", label: "Message", type: "text", default: "Hello!" }] },
  { value: "compute_hash", label: "Compute Hash", fields: [{ key: "data", label: "Data", type: "text", default: "hello" }] },
  { value: "random_fail", label: "Random Fail", fields: [{ key: "probability", label: "Fail Probability", type: "number", default: "0.5" }] },
  { value: "count_primes", label: "Count Primes", fields: [{ key: "n", label: "N (up to)", type: "number", default: "10000" }] },
  { value: "json_transform", label: "JSON Transform", fields: [{ key: "data", label: "JSON data", type: "text", default: '{"name":"John","age":"30"}' }] },
];

export default function TaskForm({ queueId }: { queueId: string }) {
  const [taskType, setTaskType] = useState(TASK_TYPES[0].value);
  const [fieldValues, setFieldValues] = useState<Record<string, string>>({});
  const createTask = useCreateTask(queueId);

  const selectedType = TASK_TYPES.find((t) => t.value === taskType)!;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const payload: Record<string, unknown> = {};
    for (const field of selectedType.fields) {
      const val = fieldValues[field.key] || field.default;
      if (field.type === "number") {
        payload[field.key] = parseFloat(val);
      } else if (field.key === "data" && taskType === "json_transform") {
        try { payload[field.key] = JSON.parse(val); } catch { payload[field.key] = {}; }
      } else {
        payload[field.key] = val;
      }
    }
    createTask.mutate({ type: taskType, payload }, { onSuccess: () => setFieldValues({}) });
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-wrap items-end gap-3">
      <div>
        <label className="text-xs font-medium text-teal-800 mb-1.5 block">Task Type</label>
        <select
          value={taskType}
          onChange={(e) => { setTaskType(e.target.value); setFieldValues({}); }}
          className="flex h-10 rounded-md border border-input bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-teal-400 focus:ring-offset-2"
        >
          {TASK_TYPES.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>
      </div>
      {selectedType.fields.map((field) => (
        <div key={field.key}>
          <label className="text-xs font-medium text-teal-800 mb-1.5 block">{field.label}</label>
          <Input
            type="text"
            value={fieldValues[field.key] ?? field.default}
            onChange={(e) => setFieldValues({ ...fieldValues, [field.key]: e.target.value })}
            className="w-48 focus-visible:ring-teal-400"
          />
        </div>
      ))}
      <Button
        type="submit"
        disabled={createTask.isPending}
        className="bg-teal-600 hover:bg-teal-700 shadow-sm"
      >
        {createTask.isPending ? "Adding..." : "+ Add Task"}
      </Button>
    </form>
  );
}
