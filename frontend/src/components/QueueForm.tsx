import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useCreateQueue } from "@/api/hooks";

export default function QueueForm() {
  const [name, setName] = useState("");
  const createQueue = useCreateQueue();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    createQueue.mutate(name.trim(), { onSuccess: () => setName("") });
  };

  return (
    <form onSubmit={handleSubmit} className="flex gap-3 items-center">
      <Input
        placeholder="Enter queue name..."
        value={name}
        onChange={(e) => setName(e.target.value)}
        className="max-w-sm focus-visible:ring-teal-400"
      />
      <Button
        type="submit"
        disabled={createQueue.isPending || !name.trim()}
        className="bg-teal-600 hover:bg-teal-700 shadow-sm"
      >
        {createQueue.isPending ? "Creating..." : "+ Create Queue"}
      </Button>
    </form>
  );
}
