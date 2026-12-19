import { useMemo } from 'react';
import { useParams } from 'react-router-dom';
import { Wrench } from 'lucide-react';
import { apiErrorMessage } from '../services/api';
import { AnalysisHeader, useAnalysis } from '../components/AnalysisHeader';
import { EmptyState, ErrorState, Loading, PageHeader } from '../components/ui';

export default function Recommendations() {
  const { id } = useParams();
  const { report, error, loading } = useAnalysis(id);

  const grouped = useMemo(() => {
    const groups = {};
    (report?.recommendations || []).forEach((rec) => {
      const cat = rec.category || 'General';
      (groups[cat] = groups[cat] || []).push(rec);
    });
    return Object.entries(groups);
  }, [report]);

  if (loading) return <Loading text="Loading recommendations…" />;
  if (error) return <ErrorState message={apiErrorMessage(error)} />;

  return (
    <div>
      <AnalysisHeader report={report} />
      <PageHeader title="Technology Recommendations" subtitle="Suggested technologies grouped by category, each with its purpose and justification for this project." />
      {grouped.length === 0 ? (
        <EmptyState title="No recommendations returned" message="The Technology Recommendation Agent did not return suggestions for this analysis." />
      ) : (
        <div className="space-y-8">
          {grouped.map(([category, recs]) => (
            <section key={category}>
              <h2 className="mb-3 flex items-center gap-2 font-semibold text-navy-900">
                <Wrench size={17} className="text-teal2-600" /> {category}
                <span className="text-sm font-normal text-slate-400">({recs.length})</span>
              </h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {recs.map((rec, i) => (
                  <article key={i} className="card p-5">
                    <h3 className="font-semibold text-navy-900">{rec.name}</h3>
                    {rec.purpose && (
                      <p className="mt-2 text-sm text-slate-700"><span className="font-medium text-navy-800">Purpose:</span> {rec.purpose}</p>
                    )}
                    {rec.justification && (
                      <p className="mt-2 text-sm leading-relaxed text-slate-500"><span className="font-medium text-navy-800">Why:</span> {rec.justification}</p>
                    )}
                  </article>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
