import { useEffect, useRef, useState } from "react";
import { Check, Loader2, X } from "lucide-react";
import { cn } from "@/lib/utils";

export interface PipelineStep {
  label: string;
  detail?: string;
  /** How long (ms) to display this step as active before advancing to the next. */
  durationMs: number;
}

interface PipelineStatusProps {
  steps: PipelineStep[];
  /** While true, auto-advance through steps with a spinner on the current one. */
  running: boolean;
  /** When true, show a red ✗ on the current step instead of advancing. */
  failed?: boolean;
  errorMessage?: string;
  className?: string;
}

/**
 * Animated step-by-step pipeline status indicator.
 * Simulates progress through `steps` using time-based advancement while
 * `running` is true.  When `running` flips to false (without failure) all
 * steps collapse to green checkmarks.
 */
export function PipelineStatus({
  steps,
  running,
  failed = false,
  errorMessage,
  className,
}: PipelineStatusProps) {
  const [currentIdx, setCurrentIdx] = useState(0);
  const prevRunning = useRef(false);

  // Reset to step 0 whenever a new run starts.
  useEffect(() => {
    if (running && !prevRunning.current) {
      setCurrentIdx(0);
    }
    prevRunning.current = running;
  }, [running]);

  // Auto-advance to the next step after durationMs, but stop at last step.
  useEffect(() => {
    if (!running || failed || currentIdx >= steps.length - 1) return;
    const t = setTimeout(
      () => setCurrentIdx((i) => Math.min(i + 1, steps.length - 1)),
      steps[currentIdx].durationMs
    );
    return () => clearTimeout(t);
  }, [running, failed, currentIdx, steps]);

  const allDone = !running && !failed;

  return (
    <div className={cn("space-y-3", className)}>
      {steps.map((step, i) => {
        const isComplete = allDone || i < currentIdx;
        const isActive = running && !failed && i === currentIdx;
        const isFailed = failed && i === currentIdx;
        const isFuture = running && !failed && i > currentIdx;

        return (
          <div
            key={i}
            className={cn(
              "flex items-start gap-3 transition-opacity duration-300",
              isFuture && "opacity-30"
            )}
          >
            {/* Status icon */}
            <div
              className={cn(
                "mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border",
                isComplete && "border-bio-green/50 bg-bio-green/10",
                isActive && "border-cyan-500/50 bg-cyan-500/10",
                isFailed && "border-red-500/50 bg-red-500/10",
                isFuture && "border-lab-border bg-lab-dark"
              )}
            >
              {isComplete && <Check className="h-3 w-3 text-bio-green" />}
              {isActive && (
                <Loader2 className="h-3 w-3 animate-spin text-cyan-400" />
              )}
              {isFailed && <X className="h-3 w-3 text-red-400" />}
              {isFuture && (
                <span className="h-1.5 w-1.5 rounded-full bg-lab-muted" />
              )}
            </div>

            {/* Label + detail */}
            <div className="min-w-0">
              <p
                className={cn(
                  "text-sm font-medium leading-tight",
                  isComplete && "text-bio-green",
                  isActive && "text-lab-text",
                  isFailed && "text-red-400",
                  isFuture && "text-lab-muted"
                )}
              >
                {step.label}
              </p>
              {isActive && step.detail && (
                <p className="mt-0.5 text-xs text-lab-muted">{step.detail}</p>
              )}
              {isFailed && errorMessage && (
                <p className="mt-1 text-xs text-red-400 opacity-80">
                  {errorMessage}
                </p>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
