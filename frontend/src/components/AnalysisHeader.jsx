import { useEffect, useState } from 'react';
import { getAnalysis } from '../services/api';
import { Badge, DataNotice, StatusBadge, formatDate } from './ui';

/** Fetches the full report once and renders title/meta + data notice above a section page. */
export function useAnalysis(id) {
  const [report, setReport] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let alive = true;
    setLoading(true);
    getAnalysis(id)
      .then((r) => { if (alive) setReport(r); })
      .catch((e) => { if (alive) setError(e); })
      .finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, [id]);
  return { report, error, loading };
}

export function AnalysisHeader({ report }) {
  if (!report) return null;
  return (
    <div className="mb-6 space-y-4">
      <div className="card p-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <h1 className="text-xl font-semibold text-navy-900">{report.title || 'Untitled analysis'}</h1>
            {report.description && <p className="mt-1 text-sm text-slate-500">{report.description}</p>}
          </div>
          <StatusBadge status={report.status} />
        </div>
        <div className="mt-3 flex flex-wrap gap-2">
          {report.domain && <Badge tone="navy">{report.domain}</Badge>}
          <Badge>Created {formatDate(report.created_at)}</Badge>
          <Badge>{(report.papers || []).length} papers</Badge>
          <Badge>{(report.gaps || []).length} gaps</Badge>
          <Badge>{(report.recommendations || []).length} recommendations</Badge>
        </div>
        {(report.search_queries || []).length > 0 && (
          <div className="mt-4 border-t border-slate-100 pt-3">
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Search queries used</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {report.search_queries.map((q, i) => <Badge key={i} tone="teal">{q}</Badge>)}
            </div>
          </div>
        )}
        {(report.errors || []).length > 0 && (
          <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
            <p className="font-medium">Some steps reported issues (partial results may be shown):</p>
            <ul className="mt-1 list-inside list-disc">
              {report.errors.map((e, i) => <li key={i}>{typeof e === 'string' ? e : JSON.stringify(e)}</li>)}
            </ul>
          </div>
        )}
      </div>
      <DataNotice notice={report.data_notice} />
    </div>
  );
}
