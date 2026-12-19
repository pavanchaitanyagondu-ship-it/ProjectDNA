import { useEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, Bot, CheckCircle2, Circle, Clock, Loader2, TriangleAlert, XCircle } from 'lucide-react';
import { apiErrorMessage, getStatus } from '../services/api';
import { ErrorState, Loading, PageHeader, StatusBadge } from '../components/ui';

const AGENT_ORDER = [
  'Orchestrator Agent',
  'Research Agent',
  'Similarity Agent',
  'Gap Analysis Agent',
  'Technology Recommendation Agent',
  'Knowledge Graph Builder',
];

const TERMINAL = ['completed', 'partial', 'failed'];

function AgentIcon({ status }) {
  if (status === 'completed') return <CheckCircle2 size={22} className="text-emerald-600" />;
  if (status === 'running') return <Loader2 size={22} className="animate-spin text-sky-600" />;
  if (status === 'partial') return <TriangleAlert size={22} className="text-amber-500" />;
  if (status === 'failed') return <XCircle size={22} className="text-red-500" />;
  return <Circle size={22} className="text-slate-300" />;
}

export default function AgentExecution() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const timer = useRef(null);

  useEffect(() => {
    let alive = true;
    const poll = async () => {
      try {
        const status = await getStatus(id);
        if (!alive) return;
        setData(status);
        setError(null);
        if (!TERMINAL.includes(status.status)) {
          timer.current = setTimeout(poll, 2000);
        }
      } catch (e) {
        if (!alive) return;
        setError(apiErrorMessage(e, 'Could not fetch agent status.'));
        timer.current = setTimeout(poll, 2000); // keep retrying; backend may still be starting
      }
    };
    poll();
    return () => { alive = false; clearTimeout(timer.current); };
  }, [id]);

  if (!data && !error) {
    return (
      <div>
        <PageHeader title="Agent Execution" subtitle="Live status reported by the backend, refreshed every 2 seconds." />
        <Loading text="Connecting to workflow…" />
      </div>
    );
  }

  const agentsByName = Object.fromEntries((data?.agents || []).map((a) => [a.name, a]));
  // Show the six known agents in order; append any extra agents the backend reports.
  const agents = [
    ...AGENT_ORDER.map((name) => agentsByName[name] || { name, status: 'pending' }),
    ...(data?.agents || []).filter((a) => !AGENT_ORDER.includes(a.name)),
  ];
  const finished = data && TERMINAL.includes(data.status);
  const hasResults = data && ['completed', 'partial'].includes(data.status);

  return (
    <div>
      <PageHeader
        title="Agent Execution"
        subtitle="Real statuses reported by the backend, polled every 2 seconds. No progress is simulated."
        action={data && <StatusBadge status={data.status} />}
      />

      {error && <div className="mb-5"><ErrorState message={`${error} Retrying…`} /></div>}
      {data?.error && <div className="mb-5"><ErrorState message={typeof data.error === 'string' ? data.error : JSON.stringify(data.error)} /></div>}

      <div className="card divide-y divide-slate-100">
        {agents.map((agent) => (
          <div key={agent.name} className="flex items-start gap-4 p-5">
            <span className="mt-0.5 shrink-0"><AgentIcon status={agent.status} /></span>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="flex items-center gap-2 font-medium text-navy-900"><Bot size={16} className="text-slate-400" /> {agent.name}</p>
                <div className="flex items-center gap-3">
                  {agent.duration_seconds != null && (
                    <span className="inline-flex items-center gap-1 text-xs text-slate-500">
                      <Clock size={13} /> {Number(agent.duration_seconds).toFixed(1)}s
                    </span>
                  )}
                  <StatusBadge status={agent.status} />
                </div>
              </div>
              {agent.error && <p className="mt-1.5 text-sm text-red-600">{typeof agent.error === 'string' ? agent.error : JSON.stringify(agent.error)}</p>}
              {agent.status === 'running' && <p className="mt-1 text-sm text-slate-500">Running… waiting for the backend to report completion.</p>}
              {agent.status === 'pending' && <p className="mt-1 text-sm text-slate-400">Waiting to start.</p>}
            </div>
          </div>
        ))}
      </div>

      {finished && (
        <div className={`mt-6 flex flex-wrap items-center justify-between gap-4 rounded-xl border p-5 ${
          hasResults ? 'border-emerald-200 bg-emerald-50' : 'border-red-200 bg-red-50'}`}>
          <div>
            <p className="font-medium text-navy-900">
              {data.status === 'completed' && 'Analysis completed.'}
              {data.status === 'partial' && 'Analysis finished with partial results.'}
              {data.status === 'failed' && 'Analysis failed.'}
            </p>
            <p className="mt-0.5 text-sm text-slate-600">
              {hasResults
                ? 'Review the research papers, similarity, gaps, recommendations and knowledge graph.'
                : 'Check the agent errors above, then try running the analysis again.'}
            </p>
          </div>
          {hasResults ? (
            <Link to={`/analysis/${id}/results`} className="btn-primary">View Results <ArrowRight size={16} /></Link>
          ) : (
            <Link to="/new" className="btn-primary">Start a New Analysis</Link>
          )}
        </div>
      )}
    </div>
  );
}
