import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { PlusCircle, Search } from 'lucide-react';
import { apiErrorMessage, getHistory } from '../services/api';
import { EmptyState, ErrorState, Loading, PageHeader, StatusBadge, formatDate } from '../components/ui';

export default function History() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [query, setQuery] = useState('');

  useEffect(() => {
    getHistory()
      .then((d) => setItems(d.items || []))
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter((i) => [i.title, i.domain, i.status].filter(Boolean).join(' ').toLowerCase().includes(q));
  }, [items, query]);

  return (
    <div>
      <PageHeader
        title="History"
        subtitle="Reopen any previous analysis to review its papers, similarity, gaps, recommendations and knowledge graph."
        action={<Link to="/new" className="btn-primary"><PlusCircle size={17} /> Start New Analysis</Link>}
      />
      <div className="relative mb-5 max-w-md">
        <Search size={17} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
        <input className="input pl-9" placeholder="Search by title, domain or status…" value={query} onChange={(e) => setQuery(e.target.value)} />
      </div>

      {loading ? <Loading text="Loading history…" />
        : error ? <ErrorState message={error} />
        : filtered.length === 0 ? (
          <EmptyState title={items.length ? 'No matching analyses' : 'No analyses yet'}
            message={items.length ? 'Try a different search term.' : 'Run your first analysis and it will appear here.'} />
        ) : (
          <div className="card overflow-x-auto">
            <table className="w-full min-w-[640px] text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                  <th className="px-5 py-3 font-semibold">Project</th>
                  <th className="px-5 py-3 font-semibold">Domain</th>
                  <th className="px-5 py-3 font-semibold">Papers</th>
                  <th className="px-5 py-3 font-semibold">Status</th>
                  <th className="px-5 py-3 font-semibold">Created</th>
                  <th className="px-5 py-3" />
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filtered.map((item) => {
                  const done = ['completed', 'partial'].includes(item.status);
                  return (
                    <tr key={item.workflow_id} className="hover:bg-slate-50">
                      <td className="max-w-xs px-5 py-3.5 font-medium text-navy-800"><span className="line-clamp-2">{item.title}</span></td>
                      <td className="px-5 py-3.5 text-slate-600">{item.domain || '—'}</td>
                      <td className="px-5 py-3.5 text-slate-600">{item.paper_count ?? 0}</td>
                      <td className="px-5 py-3.5"><StatusBadge status={item.status} /></td>
                      <td className="whitespace-nowrap px-5 py-3.5 text-slate-600">{formatDate(item.created_at)}</td>
                      <td className="px-5 py-3.5 text-right">
                        <Link className="font-medium text-teal2-700 hover:underline"
                          to={done ? `/analysis/${item.workflow_id}/results` : `/analysis/${item.workflow_id}/execution`}>
                          {done ? 'Open results' : 'View execution'}
                        </Link>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
    </div>
  );
}
