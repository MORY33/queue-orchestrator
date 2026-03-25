import { useState, useCallback } from "react";
import { Button } from "@/components/ui/button";

interface ConfirmDialogProps {
  open: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  variant?: "destructive" | "default";
  onConfirm: () => void;
  onCancel: () => void;
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel = "Confirm",
  variant = "default",
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="fixed inset-0 bg-black/40 backdrop-blur-sm" onClick={onCancel} />
      <div className="relative z-50 w-full max-w-md rounded-xl border border-teal-200 bg-white p-6 shadow-xl animate-in fade-in zoom-in-95">
        <h3 className="text-lg font-semibold text-teal-900">{title}</h3>
        <p className="mt-2 text-sm text-muted-foreground">{description}</p>
        <div className="mt-6 flex justify-end gap-3">
          <Button variant="ghost" onClick={onCancel} className="text-muted-foreground">
            Cancel
          </Button>
          <Button
            onClick={onConfirm}
            className={
              variant === "destructive"
                ? "bg-red-600 hover:bg-red-700 text-white"
                : "bg-teal-600 hover:bg-teal-700 text-white"
            }
          >
            {confirmLabel}
          </Button>
        </div>
      </div>
    </div>
  );
}

export function useConfirm() {
  const [state, setState] = useState<{
    open: boolean;
    resolve: ((value: boolean) => void) | null;
    title: string;
    description: string;
    confirmLabel: string;
    variant: "destructive" | "default";
  }>({
    open: false,
    resolve: null,
    title: "",
    description: "",
    confirmLabel: "Confirm",
    variant: "default",
  });

  const confirm = useCallback(
    (opts: { title: string; description: string; confirmLabel?: string; variant?: "destructive" | "default" }) => {
      return new Promise<boolean>((resolve) => {
        setState({
          open: true,
          resolve,
          title: opts.title,
          description: opts.description,
          confirmLabel: opts.confirmLabel ?? "Confirm",
          variant: opts.variant ?? "default",
        });
      });
    },
    []
  );

  const handleConfirm = useCallback(() => {
    state.resolve?.(true);
    setState((s) => ({ ...s, open: false, resolve: null }));
  }, [state.resolve]);

  const handleCancel = useCallback(() => {
    state.resolve?.(false);
    setState((s) => ({ ...s, open: false, resolve: null }));
  }, [state.resolve]);

  const dialog = (
    <ConfirmDialog
      open={state.open}
      title={state.title}
      description={state.description}
      confirmLabel={state.confirmLabel}
      variant={state.variant}
      onConfirm={handleConfirm}
      onCancel={handleCancel}
    />
  );

  return { confirm, dialog };
}
