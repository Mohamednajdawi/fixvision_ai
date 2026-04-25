import { Atom, FlaskConical, Microscope, Scroll } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import { cn } from "@/lib/utils";
import { useExperimentStore } from "@/store/experimentStore";

const PHASES = [
  {
    num: 1,
    label: "Hypothesis Lab",
    path: "/",
    icon: FlaskConical,
    description: "Define & analyse",
  },
  {
    num: 2,
    label: "Literature Scan",
    path: "/search",
    icon: Microscope,
    description: "Novelty check",
  },
  {
    num: 3,
    label: "Protocol Forge",
    path: "/protocol",
    icon: Scroll,
    description: "Generate plan",
  },
] as const;

/** Top stepper bar showing the 3 scientific phases. */
export function PhaseNav() {
  const { pathname } = useLocation();
  const { experimentId, analysis, noveltyResult } = useExperimentStore();

  const isUnlocked = (num: number) => {
    if (num === 1) return true;
    if (num === 2) return !!experimentId && !!analysis;
    if (num === 3) return !!noveltyResult;
    return false;
  };

  const activeNum =
    pathname === "/" ? 1 : pathname === "/search" ? 2 : 3;

  return (
    <nav className="flex items-center justify-between gap-2 px-6 py-4">
      {PHASES.map((phase, i) => {
        const Icon = phase.icon;
        const active = activeNum === phase.num;
        const done = activeNum > phase.num;
        const unlocked = isUnlocked(phase.num);

        return (
          <div key={phase.num} className="flex flex-1 items-center">
            <Link
              to={phase.path}
              className={cn(
                "group flex flex-1 items-center gap-3 rounded-xl border px-4 py-3 transition-all",
                active
                  ? "border-cyan-500/50 bg-cyan-500/5 shadow-glow"
                  : done
                  ? "border-bio-green/30 bg-bio-green/5"
                  : unlocked
                  ? "border-lab-border bg-lab-card hover:border-lab-border-bright hover:bg-lab-card-hover"
                  : "pointer-events-none border-lab-border/40 bg-lab-dark/50 opacity-40"
              )}
            >
              <div
                className={cn(
                  "flex h-9 w-9 shrink-0 items-center justify-center rounded-full border text-sm font-bold transition-all",
                  active
                    ? "border-cyan-500 bg-cyan-500/20 text-cyan-400 shadow-glow"
                    : done
                    ? "border-bio-green bg-bio-green/20 text-bio-green"
                    : "border-lab-border text-lab-muted"
                )}
              >
                {done ? "✓" : <Icon className="h-4 w-4" />}
              </div>
              <div className="min-w-0 flex-1">
                <div
                  className={cn(
                    "text-sm font-semibold",
                    active ? "text-cyan-400" : done ? "text-bio-green" : "text-lab-text-dim"
                  )}
                >
                  {phase.label}
                </div>
                <div className="text-xs text-lab-muted">{phase.description}</div>
              </div>
            </Link>

            {i < PHASES.length - 1 && (
              <div
                className={cn(
                  "mx-2 h-px w-8 flex-shrink-0 transition-all",
                  done ? "bg-bio-green/40" : "bg-lab-border"
                )}
              />
            )}
          </div>
        );
      })}

      <div className="ml-4 flex items-center gap-2 text-xs text-lab-muted">
        <Atom className="h-4 w-4 animate-spin_slow text-cyan-500/50" />
        <span className="font-mono">FixVision AI</span>
      </div>
    </nav>
  );
}
