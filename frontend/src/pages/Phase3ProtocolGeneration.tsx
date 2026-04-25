import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  CheckCircle,
  ChevronDown,
  ChevronRight,
  ClipboardList,
  Clock,
  DollarSign,
  FlaskConical,
  Package,
  Scroll,
  ShieldCheck,
  Zap,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useExperimentStore } from "@/store/experimentStore";
import { useTriggerPlanGeneration, usePlan, usePlanStream } from "@/hooks/usePlan";
import {
  PipelineStatus,
  type PipelineStep,
} from "@/components/shared/PipelineStatus";
import { formatCurrency, formatDuration } from "@/lib/utils";
import type { Plan } from "@/types/api";

type Tab = "protocol" | "materials" | "budget" | "timeline" | "validation";

const TABS: { id: Tab; label: string; icon: React.ElementType }[] = [
  { id: "protocol", label: "Protocol", icon: ClipboardList },
  { id: "materials", label: "Materials", icon: Package },
  { id: "budget", label: "Budget", icon: DollarSign },
  { id: "timeline", label: "Timeline", icon: Clock },
  { id: "validation", label: "Validation", icon: ShieldCheck },
];

const GENERATION_STEPS: PipelineStep[] = [
  {
    label: "Queueing specialist agents",
    detail: "Dispatching to the AI worker pool",
    durationMs: 1000,
  },
  {
    label: "Running specialist agents",
    detail: "Biologist · Chemist · Budget Analyst · Timeline Planner",
    durationMs: 8000,
  },
  {
    label: "Merging agent outputs",
    detail: "Synthesising into a single coherent protocol",
    durationMs: 3000,
  },
  {
    label: "Finalising protocol",
    detail: "Validating structure and reagent catalog numbers",
    durationMs: 2000,
  },
  {
    label: "Protocol ready",
    detail: "All sections generated successfully",
    durationMs: 0,
  },
];

/** Phase 3 — Protocol Forge: generate and explore the experiment plan. */
export function Phase3ProtocolGeneration() {
  const navigate = useNavigate();
  const { experimentId, analysis, noveltyResult } = useExperimentStore();

  const [streaming, setStreaming] = useState(false);
  const [activeTab, setActiveTab] = useState<Tab>("protocol");
  const [expandedStep, setExpandedStep] = useState<number | null>(null);

  const triggerMutation = useTriggerPlanGeneration(experimentId);
  const { data: planResponse } = usePlan(experimentId);
  const streamState = usePlanStream(experimentId, streaming);

  const plan = planResponse?.plan;

  const handleGenerate = useCallback(() => {
    if (!experimentId || triggerMutation.isPending) return;
    triggerMutation.mutate(undefined, {
      onSuccess: () => setStreaming(true),
    });
  }, [experimentId, triggerMutation]);

  if (!experimentId || !analysis) {
    return (
      <div className="flex flex-col items-center gap-4 py-20 text-center animate-fade_up">
        <Scroll className="h-12 w-12 text-lab-muted/40" />
        <p className="text-lab-text-dim">
          Complete Phase 1 and Phase 2 first.
        </p>
        <Button variant="secondary" onClick={() => navigate("/")}>
          <ArrowLeft className="mr-2 h-4 w-4" /> Back to start
        </Button>
      </div>
    );
  }

  return (
    <div className="animate-fade_up space-y-8">
      {/* Header */}
      <div className="space-y-2 text-center">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full border border-cyan-500/30 bg-cyan-500/10 shadow-glow">
          <Scroll className="h-7 w-7 text-cyan-400" />
        </div>
        <h1 className="text-3xl font-bold tracking-tight text-lab-text">
          Protocol Forge
        </h1>
        <p className="text-lab-text-dim">
          Multi-agent AI generates a complete, actionable experiment plan.
        </p>
      </div>

      {/* Context summary */}
      <Card className="mx-auto max-w-2xl border-lab-border/50">
        <CardContent className="py-4 flex flex-wrap items-center gap-3">
          <FlaskConical className="h-4 w-4 text-cyan-400" />
          <span className="text-sm text-lab-text-dim">{analysis.domain}</span>
          {analysis.keywords.slice(0, 3).map((kw) => (
            <Badge key={kw} variant="cyan">{kw}</Badge>
          ))}
          {noveltyResult && (
            <Badge
              variant={
                noveltyResult.signal === "not_found"
                  ? "green"
                  : noveltyResult.signal === "similar_exists"
                  ? "amber"
                  : "red"
              }
            >
              {noveltyResult.signal.replace(/_/g, " ")}
            </Badge>
          )}
        </CardContent>
      </Card>

      {/* Generate button / streaming */}
      <div className="mx-auto max-w-2xl space-y-4">
        {!plan && (
          <Button
            className="w-full"
            size="lg"
            onClick={handleGenerate}
            disabled={triggerMutation.isPending || streaming}
          >
            {triggerMutation.isPending || streaming ? (
              <Zap className="mr-2 h-5 w-5 animate-pulse" />
            ) : (
              <Zap className="mr-2 h-5 w-5" />
            )}
            {streaming ? "Generating Protocol…" : "Generate Protocol"}
          </Button>
        )}

        {/* SSE pipeline progress */}
        {streaming && !streamState.done && (
          <Card className="border-lab-border">
            <CardContent className="py-5">
              <PipelineStatus
                steps={GENERATION_STEPS}
                running={streaming && !streamState.done}
                failed={!!streamState.error}
                errorMessage={streamState.error ?? undefined}
              />
            </CardContent>
          </Card>
        )}

        {streamState.error && (
          <Card className="border-red-500/20 bg-red-500/5">
            <CardContent className="py-4 text-sm text-red-400">
              {streamState.error}
            </CardContent>
          </Card>
        )}
      </div>

      {/* Plan display */}
      {plan && (
        <div className="space-y-6 animate-fade_up">
          {/* Plan header bar */}
          <div className="flex items-center justify-between rounded-xl border border-bio-green/20 bg-bio-green/5 px-5 py-3">
            <div className="flex items-center gap-3">
              <CheckCircle className="h-5 w-5 text-bio-green" />
              <div>
                <p className="text-sm font-semibold text-bio-green">Protocol Ready</p>
                <p className="text-xs text-lab-muted">
                  v{plan.version} ·{" "}
                  {new Date(plan.generated_at).toLocaleDateString()}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-4 text-xs text-lab-muted">
              <span>{plan.protocol.length} steps</span>
              <span>
                {formatCurrency(plan.budget.total_usd)}
              </span>
              <span>
                {plan.timeline.reduce((a, t) => Math.max(a, t.start_day + t.duration_days), 0)} days
              </span>
            </div>
          </div>

          {/* Tab bar */}
          <div className="flex gap-1 rounded-xl border border-lab-border bg-lab-dark p-1">
            {TABS.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setActiveTab(id)}
                className={`flex flex-1 items-center justify-center gap-2 rounded-lg px-3 py-2 text-xs font-medium transition-all ${
                  activeTab === id
                    ? "bg-lab-card text-cyan-400 shadow-card"
                    : "text-lab-muted hover:text-lab-text"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {label}
              </button>
            ))}
          </div>

          {/* Tab content */}
          <div className="animate-fade_up">
            {activeTab === "protocol" && <ProtocolTab plan={plan} expandedStep={expandedStep} setExpandedStep={setExpandedStep} />}
            {activeTab === "materials" && <MaterialsTab plan={plan} />}
            {activeTab === "budget" && <BudgetTab plan={plan} />}
            {activeTab === "timeline" && <TimelineTab plan={plan} />}
            {activeTab === "validation" && <ValidationTab plan={plan} />}
          </div>

          <div className="flex gap-3 pt-2">
            <Button variant="secondary" className="flex-1" onClick={() => navigate("/search")}>
              <ArrowLeft className="mr-2 h-4 w-4" /> Back to Scan
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

// ── Sub-components ─────────────────────────────────────────────────────────────

function ProtocolTab({
  plan,
  expandedStep,
  setExpandedStep,
}: {
  plan: Plan;
  expandedStep: number | null;
  setExpandedStep: (n: number | null) => void;
}) {
  return (
    <div className="space-y-3">
      {plan.protocol.map((step) => {
        const open = expandedStep === step.step_number;
        return (
          <Card
            key={step.step_number}
            className="cursor-pointer transition-all hover:border-lab-border-bright"
            onClick={() => setExpandedStep(open ? null : step.step_number)}
          >
            <CardContent className="py-4">
              <div className="flex items-start gap-4">
                <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-cyan-500/30 bg-cyan-500/10 text-xs font-bold text-cyan-400">
                  {step.step_number}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <p className="font-semibold text-lab-text text-sm">{step.title}</p>
                    <div className="flex items-center gap-2 shrink-0">
                      <Badge variant="outline">
                        <Clock className="mr-1 h-3 w-3" />
                        {formatDuration(step.duration_minutes)}
                      </Badge>
                      {open ? (
                        <ChevronDown className="h-4 w-4 text-lab-muted" />
                      ) : (
                        <ChevronRight className="h-4 w-4 text-lab-muted" />
                      )}
                    </div>
                  </div>
                  {open && (
                    <div className="mt-3 space-y-2 animate-fade_up">
                      <p className="text-sm text-lab-text-dim leading-relaxed">
                        {step.description}
                      </p>
                      {step.notes && (
                        <div className="rounded-lg border border-amber-500/20 bg-amber-500/5 px-3 py-2 text-xs text-amber-300">
                          <span className="font-medium">Note: </span>
                          {step.notes}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}

function MaterialsTab({ plan }: { plan: Plan }) {
  return (
    <div className="overflow-hidden rounded-xl border border-lab-border">
      <table className="w-full text-sm">
        <thead className="bg-lab-dark text-lab-muted text-xs uppercase tracking-wider">
          <tr>
            {["Reagent / Material", "Catalog #", "Supplier", "Qty", "Cost"].map((h) => (
              <th key={h} className="px-4 py-3 text-left font-medium">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-lab-border/50">
          {plan.materials.map((m, i) => (
            <tr key={i} className="transition-colors hover:bg-lab-card">
              <td className="px-4 py-3 font-medium text-lab-text">{m.name}</td>
              <td className="px-4 py-3 font-mono text-lab-text-dim text-xs">
                {m.catalog_number ?? "—"}
              </td>
              <td className="px-4 py-3 text-lab-text-dim">{m.supplier ?? "—"}</td>
              <td className="px-4 py-3 text-lab-text-dim">
                {m.quantity} {m.unit}
              </td>
              <td className="px-4 py-3 text-bio-green">
                {formatCurrency(m.estimated_cost_usd)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function BudgetTab({ plan }: { plan: Plan }) {
  return (
    <div className="space-y-4">
      <div className="overflow-hidden rounded-xl border border-lab-border">
        <table className="w-full text-sm">
          <thead className="bg-lab-dark text-xs uppercase tracking-wider text-lab-muted">
            <tr>
              {["Category", "Description", "Cost"].map((h) => (
                <th key={h} className="px-4 py-3 text-left font-medium">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-lab-border/50">
            {plan.budget.line_items.map((item, i) => (
              <tr key={i} className="hover:bg-lab-card transition-colors">
                <td className="px-4 py-3">
                  <Badge variant="outline">{item.category}</Badge>
                </td>
                <td className="px-4 py-3 text-lab-text-dim">{item.description}</td>
                <td className="px-4 py-3 text-bio-green">
                  {formatCurrency(item.cost_usd)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex items-center justify-between rounded-xl border border-bio-green/20 bg-bio-green/5 px-5 py-4">
        <span className="font-semibold text-lab-text">Total Estimated Budget</span>
        <span className="text-2xl font-bold text-bio-green">
          {formatCurrency(plan.budget.total_usd)}
        </span>
      </div>
    </div>
  );
}

function TimelineTab({ plan }: { plan: Plan }) {
  const totalDays = plan.timeline.reduce(
    (a, t) => Math.max(a, t.start_day + t.duration_days),
    0
  );
  return (
    <div className="space-y-3">
      {plan.timeline.map((phase, i) => {
        const left = totalDays > 0 ? (phase.start_day / totalDays) * 100 : 0;
        const width = totalDays > 0 ? (phase.duration_days / totalDays) * 100 : 0;
        return (
          <Card key={i}>
            <CardContent className="py-4 space-y-3">
              <div className="flex items-center justify-between">
                <p className="font-semibold text-sm text-lab-text">{phase.phase}</p>
                <div className="flex items-center gap-3 text-xs text-lab-muted">
                  <span>Day {phase.start_day}–{phase.start_day + phase.duration_days}</span>
                  <Badge variant="outline">{phase.duration_days}d</Badge>
                </div>
              </div>
              <p className="text-xs text-lab-text-dim">{phase.description}</p>
              {/* Gantt bar */}
              <div className="relative h-4 rounded-full bg-lab-dark border border-lab-border overflow-hidden">
                <div
                  className="absolute h-full rounded-full bg-gradient-to-r from-cyan-500 to-bio-green opacity-80 transition-all"
                  style={{ left: `${left}%`, width: `${width}%` }}
                />
              </div>
              {phase.dependencies.length > 0 && (
                <div className="flex items-center gap-1.5 text-xs text-lab-muted">
                  <span className="font-medium">Depends on:</span>
                  {phase.dependencies.map((d) => (
                    <Badge key={d} variant="outline">{d}</Badge>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}

function ValidationTab({ plan }: { plan: Plan }) {
  const va = plan.validation_approach;
  const sections = [
    { label: "Success Criteria", items: va.success_criteria, color: "text-bio-green", icon: CheckCircle },
    { label: "Failure Criteria", items: va.failure_criteria, color: "text-red-400", icon: ShieldCheck },
    { label: "Measurement Methods", items: va.measurement_methods, color: "text-cyan-400", icon: FlaskConical },
  ];
  return (
    <div className="grid gap-4 sm:grid-cols-1">
      {sections.map(({ label, items, color, icon: Icon }) => (
        <Card key={label}>
          <CardHeader>
            <CardTitle className={`flex items-center gap-2 text-sm ${color}`}>
              <Icon className="h-4 w-4" />
              {label}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {items.map((item, i) => (
                <li key={i} className="flex items-start gap-3 text-sm text-lab-text-dim">
                  <span className={`mt-1 h-1.5 w-1.5 shrink-0 rounded-full ${color.replace("text-", "bg-")}`} />
                  {item}
                </li>
              ))}
              {items.length === 0 && (
                <li className="text-sm text-lab-muted">None specified</li>
              )}
            </ul>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
