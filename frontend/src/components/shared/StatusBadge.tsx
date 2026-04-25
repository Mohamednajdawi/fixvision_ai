import { cn } from "@/lib/utils";
import type { ExperimentStatus } from "@/types/api";

const STATUS_MAP: Record<
  ExperimentStatus,
  { label: string; dot: string; text: string }
> = {
  pending: { label: "Pending", dot: "bg-lab-muted", text: "text-lab-muted" },
  analysing: { label: "Analysing…", dot: "bg-amber-400 animate-pulse", text: "text-amber-400" },
  ready_for_search: { label: "Analysis Done", dot: "bg-bio-green", text: "text-bio-green" },
  searching: { label: "Searching…", dot: "bg-cyan-400 animate-pulse", text: "text-cyan-400" },
  ready_for_generation: { label: "Search Done", dot: "bg-bio-green", text: "text-bio-green" },
  generating: { label: "Generating…", dot: "bg-cyan-400 animate-pulse", text: "text-cyan-400" },
  complete: { label: "Complete", dot: "bg-bio-green", text: "text-bio-green" },
  failed: { label: "Failed", dot: "bg-red-500", text: "text-red-400" },
};

export interface StatusBadgeProps {
  status: ExperimentStatus;
  className?: string;
}

/** Dot + label for experiment status. */
export function StatusBadge({ status, className }: StatusBadgeProps) {
  const cfg = STATUS_MAP[status];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-2 rounded-full border border-lab-border/50 bg-lab-card px-3 py-1 text-xs font-medium",
        cfg.text,
        className
      )}
    >
      <span className={cn("h-1.5 w-1.5 rounded-full", cfg.dot)} />
      {cfg.label}
    </span>
  );
}
