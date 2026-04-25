import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { ExperimentStatus, QuestionAnalysis, NoveltyResult, Plan } from "@/types/api";

export type Phase = 1 | 2 | 3;

interface ExperimentState {
  experimentId: string | null;
  activePhase: Phase;
  status: ExperimentStatus | null;
  analysis: QuestionAnalysis | null;
  noveltyResult: NoveltyResult | null;
  plan: Plan | null;
  setExperimentId: (id: string) => void;
  setActivePhase: (phase: Phase) => void;
  setStatus: (status: ExperimentStatus) => void;
  setAnalysis: (analysis: QuestionAnalysis) => void;
  setNoveltyResult: (result: NoveltyResult) => void;
  setPlan: (plan: Plan) => void;
  reset: () => void;
}

const INITIAL: Pick<ExperimentState, "experimentId" | "activePhase" | "status" | "analysis" | "noveltyResult" | "plan"> = {
  experimentId: null,
  activePhase: 1,
  status: null,
  analysis: null,
  noveltyResult: null,
  plan: null,
};

export const useExperimentStore = create<ExperimentState>()(
  persist(
    (set) => ({
      ...INITIAL,
      setExperimentId: (id) => set({ experimentId: id }),
      setActivePhase: (phase) => set({ activePhase: phase }),
      setStatus: (status) => set({ status }),
      setAnalysis: (analysis) => set({ analysis }),
      setNoveltyResult: (noveltyResult) => set({ noveltyResult }),
      setPlan: (plan) => set({ plan }),
      reset: () => set(INITIAL),
    }),
    { name: "fixvision-experiment" }
  )
);
