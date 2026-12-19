import { useParams } from 'react-router-dom';
import { Compass, FileText } from 'lucide-react';
import { apiErrorMessage } from '../services/api';
import { AnalysisHeader, useAnalysis } from '../components/AnalysisHeader';
import { Badge, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui';

export default function Gaps() {
  const { id } = useParams();
  const { report, error, loading } = useAnalysis(id);
  if (loading) return <Loading text="Loading research gaps…" />;
  if (error) return <ErrorState message={apiErrorMessage(error)} />;

  const gaps = report?.gaps || [];
  const paperById = Object.fromEntries((report?.papers || []).map((p) => [String(p.id), p]));

  return (
    <div>
      <AnalysisHeader report={report} />
      <PageHeader
        title="Research Gaps"
        subtitle="Gaps identified from the collected literature. Each gap links to its supporting papers and states whether it was stated explicitly in the sources or inferred by the agent."
      />
      {gaps.length === 0 ? (
        <EmptyState title="No gaps identified" message="The Gap Analysis Agent did not return gaps for this analysis. This does not prove none exist — check the data notice and agent status." />
      ) : (
        <div className="space-y-5">
          {gaps.map((gap, i) => {
            const inferred = (gap.explicit_or_inferred || '').toLowerCase().includes('infer');
            return (
              <article key={i} className="card p-5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <h3 className="font-semibold text-navy-900">{gap.title}</h3>
                  <div className="flex flex-wrap gap-2">
                    {gap.category && <Badge tone="navy">{gap.category}</Badge>}
                    {gap.explicit_or_inferred && (
                      <Badge tone={inferred ? 'violet' : 'emerald'}>
                        {inferred ? 'Inferred by agent' : 'Explicit in sources'}
                      </Badge>
                    )}
                    {gap.evidence_availability && <Badge tone="amber">Evidence: {gap.evidence_availability}</Badge>}
                  </div>
                </div>
                {gap.explanation && <p className="mt-3 text-sm leading-relaxed text-slate-700">{gap.explanation}</p>}
                {gap.suggested_direction && (
                  <div className="mt-4 flex items-start gap-3 rounded-lg bg-teal2-50 p-4 text-sm text-teal2-700">
                    <Compass size={18} className="mt-0.5 shrink-0" />
                    <p><span className="font-medium">Suggested direction:</span> {gap.suggested_direction}</p>
                  </div>
                )}
                {(gap.supporting_paper_ids || []).length > 0 && (
                  <div className="mt-4 border-t border-slate-100 pt-3">
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Supporting evidence</p>
                    <ul className="mt-2 space-y-1.5">
                      {gap.supporting_paper_ids.map((pid) => {
                        const paper = paperById[String(pid)];
                        return (
                          <li key={pid} className="flex items-start gap-2 text-sm text-slate-600">
                            <FileText size={15} className="mt-0.5 shrink-0 text-slate-400" />
                            {paper ? <span>{paper.title}{paper.year ? ` (${paper.year})` : ''} <span className="text-xs text-slate-400">[{pid}]</span></span>
                                   : <span>Paper ID: {pid}</span>}
                          </li>
                        );
                      })}
                    </ul>
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
