import { Outlet } from "react-router-dom";
import { PhaseNav } from "./PhaseNav";

/** Root layout — grid background + sticky phase nav. */
export function AppLayout() {
  return (
    <div className="min-h-screen bg-lab-void bg-grid-pattern bg-grid bg-radial-glow font-sans text-lab-text">
      <div className="pointer-events-none fixed inset-0 bg-radial-glow" />
      <div className="relative z-10 mx-auto max-w-5xl">
        <header className="sticky top-0 z-20 border-b border-lab-border/50 bg-lab-void/80 backdrop-blur-md">
          <PhaseNav />
        </header>
        <main className="px-6 py-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
