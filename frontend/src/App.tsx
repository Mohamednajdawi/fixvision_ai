import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "@/components/layout/AppLayout";
import { Phase1QuestionAnalysis } from "@/pages/Phase1QuestionAnalysis";
import { Phase2LiteratureSearch } from "@/pages/Phase2LiteratureSearch";
import { Phase3ProtocolGeneration } from "@/pages/Phase3ProtocolGeneration";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 10_000,
      retry: 1,
    },
  },
});

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route index element={<Phase1QuestionAnalysis />} />
            <Route path="search" element={<Phase2LiteratureSearch />} />
            <Route path="protocol" element={<Phase3ProtocolGeneration />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
