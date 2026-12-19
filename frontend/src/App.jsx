import { lazy, Suspense } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import { Loading } from './components/ui';

const Dashboard = lazy(() => import('./pages/Dashboard'));
const NewAnalysis = lazy(() => import('./pages/NewAnalysis'));
const AgentExecution = lazy(() => import('./pages/AgentExecution'));
const ResearchResults = lazy(() => import('./pages/ResearchResults'));
const Similarity = lazy(() => import('./pages/Similarity'));
const Gaps = lazy(() => import('./pages/Gaps'));
const Recommendations = lazy(() => import('./pages/Recommendations'));
const KnowledgeGraph = lazy(() => import('./pages/KnowledgeGraph'));
const History = lazy(() => import('./pages/History'));

export default function App() {
  return (
    <Suspense fallback={<Loading text="Loading page…" />}>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="new" element={<NewAnalysis />} />
          <Route path="history" element={<History />} />
          <Route path="analysis/:id/execution" element={<AgentExecution />} />
          <Route path="analysis/:id/results" element={<ResearchResults />} />
          <Route path="analysis/:id/similarity" element={<Similarity />} />
          <Route path="analysis/:id/gaps" element={<Gaps />} />
          <Route path="analysis/:id/recommendations" element={<Recommendations />} />
          <Route path="analysis/:id/graph" element={<KnowledgeGraph />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Suspense>
  );
}
