import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
});

export interface Queue {
  id: string;
  name: string;
  created_at: string;
  task_count: number;
}

export interface Task {
  id: string;
  queue_id: string;
  type: string;
  payload_json: string | null;
  status: "PENDING" | "RUNNING" | "COMPLETED" | "FAILED" | "CANCELLED";
  result_json: string | null;
  error: string | null;
  celery_task_id: string | null;
  created_at: string;
}

export const queuesApi = {
  list: () => api.get<Queue[]>("/queues").then((r) => r.data),
  create: (name: string) => api.post<Queue>("/queues", { name }).then((r) => r.data),
  update: (id: string, name: string) => api.put<Queue>(`/queues/${id}`, { name }).then((r) => r.data),
  delete: (id: string) => api.delete(`/queues/${id}`),
  getTasks: (id: string) => api.get<Task[]>(`/queues/${id}/tasks`).then((r) => r.data),
  createTask: (id: string, type: string, payload?: Record<string, unknown>) =>
    api.post<Task>(`/queues/${id}/tasks`, { type, payload }).then((r) => r.data),
  start: (id: string) => api.post<{ dispatched: number }>(`/queues/${id}/start`).then((r) => r.data),
  restart: (id: string) => api.post<{ restarted: number }>(`/queues/${id}/restart`).then((r) => r.data),
};

export const tasksApi = {
  get: (id: string) => api.get<Task>(`/tasks/${id}`).then((r) => r.data),
  cancel: (id: string) => api.post<Task>(`/tasks/${id}/cancel`).then((r) => r.data),
  retry: (id: string) => api.post<Task>(`/tasks/${id}/retry`).then((r) => r.data),
};

const EXAMPLE_DATA = [
  {
    name: "Email Notifications",
    tasks: [
      { type: "echo", payload: { message: "Welcome email sent to user@example.com" } },
      { type: "wait", payload: { seconds: 3 } },
      { type: "echo", payload: { message: "Password reset email queued" } },
    ],
  },
  {
    name: "Data Processing",
    tasks: [
      { type: "compute_hash", payload: { data: "sensitive-document-v2.pdf" } },
      { type: "count_primes", payload: { n: 50000 } },
      { type: "json_transform", payload: { data: { first_name: "Alice", last_name: "Smith", role: "admin" } } },
    ],
  },
  {
    name: "Reliability Tests",
    tasks: [
      { type: "random_fail", payload: { probability: 0.7 } },
      { type: "random_fail", payload: { probability: 0.3 } },
      { type: "wait", payload: { seconds: 1 } },
      { type: "random_fail", payload: { probability: 0.5 } },
    ],
  },
];

export async function loadExampleData() {
  for (const q of EXAMPLE_DATA) {
    const queue = await queuesApi.create(q.name);
    for (const t of q.tasks) {
      await queuesApi.createTask(queue.id, t.type, t.payload);
    }
  }
}
