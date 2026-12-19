import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, CheckCircle2, FolderSearch, Layers, PlusCircle, Workflow } from 'lucide-react';
import { apiErrorMessage, getHistory } from '../services/api';
import { EmptyState, ErrorState, Loading, PageHeader, StatusBadge, formatDate } from '../components/ui';

const WORKFLOW = [
  ['Orchestrator Agent', 'Plans the analysis and coordinates the other agents.'],
  ['Research Agent', 'Searches scholarly sources (e.g. OpenAlex) for related papers.'],
  ['Similarity Agent', 'Compares your project conceptually with papers and example projects.'],
  ['Gap Analysis Agent', 'Identifies evidence-linked research gaps and novelty directions.'],
  ['Technology Recommendation Agent', 'Suggests technologies matched to the project and its gaps.'],
  ['Knowledge Graph Builder', 'Links project, papers, authors, topics and technologies in a graph.'],
];

export default function Dashboard() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getHistory()
      .then((d) => setItems(d.items || []))
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  }, []);

  const stats = useMemo(() => ({
    total: items.length,
    finished: items.filter((i) => ['completed', 'partial'].includes(i.status)).length,
    papers: items.reduce((sum, i) => sum + (i.paper_count || 0), 0),
    domains: new Set(items.map((i) => i.domain).filter(Boolean)).size,
  }), [items]);

  const statCards = [
    { label: 'Total analyses', value: stats.total, icon: FolderSearch },
    { label: 'Completed / partial', value: stats.finished, icon: CheckCircle2 },
    { label: 'Papers collected', value: stats.papers, icon: BookOpen },
    { label: 'Domains explored', value: stats.domains, icon: Layers },
  ];

  return (
    <div>
      <PageHeader
        title="Dashboard"
        subtitle="ProjectDNA analyses a proposed project against published research to surface similar work, evidence-linked research gaps, technology recommendations and a knowledge graph — supporting novelty assessment before you build."
        action={<Link to="/new" className="btn-primary"><PlusCircle size={17} /> Start New Analysis</Link>}
      />

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {statCards.map(({ label, value, icon: Icon }) => (
          <div key={label} className="card p-5">
            <Icon size={20} className="text-teal2-600" />
            <p className="mt-3 text-3xl font-semibold text-navy-900">{loading ? '—' : value}</p>
            <p className="mt-1 text-sm text-slate-500">{label}</p>
          </div>
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-5">
        <section className="card p-5 lg:col-span-3">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-navy-900">Previous analyses</h2>
            <Link to="/history" className="inline-flex items-center gap-1 text-sm font-medium text-teal2-700 hover:underline">View all <ArrowRight size={15} /></Link>
          </div>
          {loading ? <Loading text="Loading history…" />
            : error ? <ErrorState message={error} />
            : items.length === 0 ? (
              <EmptyState title="No analyses yet" message="Start your first analysis to see it here. Results, papers and gaps will be saved to history automatically." />
            ) : (
              <ul className="divide-y divide-slate-100">
                {items.slice(0, 6).map((item) => (
                  <li key={item.workflow_id}>
                    <Link to={['completed', 'partial'].includes(item.status) ? `/analysis/${item.workflow_id}/results` : `/analysis/${item.workflow_id}/execution`}
                      className="flex items-center justify-between gap-3 py-3 hover:bg-slate-50">
                      <div className="min-w-0">
                        <p className="truncate font-medium text-navy-800">{item.title}</p>
                        <p className="text-xs text-slate-500">{item.domain || 'No domain'} · {item.paper_count ?? 0} papers · {formatDate(item.created_at)}</p>
                      </div>
                      <StatusBadge status={item.status} />
                    </Link>
                  </li>
                ))}
              </ul>
            )}
        </section>

        <section className="card p-5 lg:col-span-2">
          <h2 className="mb-1 flex items-center gap-2 font-semibold text-navy-900"><Workflow size={18} className="text-teal2-600" /> How the workflow runs</h2>
          <p className="mb-4 text-sm text-slate-500">Six agents run in sequence. Their live status is shown during execution — no simulated progress.</p>
          <ol className="space-y-3">
            {WORKFLOW.map(([name, desc], i) => (
              <li key={name} className="flex gap-3">
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-navy-800 text-xs font-semibold text-white">{i + 1}</span>
                <div>
                  <p className="text-sm font-medium text-navy-800">{name}</p>
                  <p className="text-sm text-slate-500">{desc}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>
      </div>
    </div>
  );
}
