import { useMemo } from 'react';
import { useParams } from 'react-router-dom';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Info } from 'lucide-react';
import { apiErrorMessage } from '../services/api';
import { AnalysisHeader, useAnalysis } from '../components/AnalysisHeader';
import { Badge, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui';

const pct = (score) => {
  const n = Number(score) || 0;
  return n <= 1 ? n * 100 : n; // accept 0–1 or 0–100 from backend
};

export default function Similarity() {
  const { id } = useParams();
  const { report, error, loading } = useAnalysis(id);

  const items = useMemo(
    () => [...(report?.similarity || [])].sort((a, b) => pct(b.score) - pct(a.score)),
    [report],
  );
  const chartData = items.map((item, i) => ({
    name: `#${i + 1}`,
    title: item.title,
    score: Math.round(pct(item.score) * 10) / 10,
    type: item.record_type,
  }));

  if (loading) return <Loading text="Loading similarity results…" />;
  if (error) return <ErrorState message={apiErrorMessage(error)} />;

  return (
    <div>
      <AnalysisHeader report={report} />
      <PageHeader title="Similarity Analysis" subtitle="Existing work ranked by conceptual similarity to your proposed project, highest first." />

      <div className="mb-6 flex items-start gap-3 rounded-xl border border-navy-100 bg-navy-50 p-4 text-sm text-navy-800">
        <Info size={18} className="mt-0.5 shrink-0" />
        <p>
          <strong>How to read these scores:</strong> they measure conceptual / semantic overlap between your project
          description and each record. They are <strong>not plagiarism percentages</strong> and do not by themselves
          prove or disprove novelty — use the common concepts and key differences below to judge.
        </p>
      </div>

      {items.length === 0 ? (
        <EmptyState title="No similarity records" message="The Similarity Agent did not return comparisons for this analysis." />
      ) : (
        <>
          <section className="card mb-6 p-5">
            <h2 className="mb-4 font-semibold text-navy-900">Similarity scores</h2>
            <div style={{ width: '100%', height: Math.max(180, chartData.length * 38) }}>
              <ResponsiveContainer>
                <BarChart data={chartData} layout="vertical" margin={{ left: 8, right: 24 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                  <XAxis type="number" domain={[0, 100]} unit="%" />
                  <YAxis type="category" dataKey="name" width={36} />
                  <Tooltip formatter={(v) => [`${v}%`, 'Similarity']} labelFormatter={(_, payload) => payload?.[0]?.payload?.title || ''} />
                  <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                    {chartData.map((d, i) => (
                      <Cell key={i} fill={d.type === 'example_project' ? '#d97706' : '#0f766e'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-2 flex gap-5 text-xs text-slate-500">
              <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-teal2-600" /> Published paper</span>
              <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-amber-600" /> Illustrative example project</span>
            </div>
          </section>

          <div className="space-y-5">
            {items.map((item, i) => {
              const score = pct(item.score);
              const isExample = item.record_type === 'example_project';
              return (
                <article key={i} className="card p-5">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Rank #{i + 1}</p>
                      <h3 className="mt-0.5 font-semibold text-navy-900">{item.title}</h3>
                    </div>
                    <div className="flex items-center gap-2">
                      {isExample
                        ? <Badge tone="amber">Illustrative example project</Badge>
                        : <Badge tone="teal">Published paper</Badge>}
                      <span className="text-lg font-semibold text-navy-900">{score.toFixed(1)}%</span>
                    </div>
                  </div>
                  <div className="mt-3 h-2.5 overflow-hidden rounded-full bg-slate-100">
                    <div className={`h-full rounded-full ${isExample ? 'bg-amber-500' : 'bg-teal2-600'}`}
                      style={{ width: `${Math.min(100, Math.max(0, score))}%` }} />
                  </div>
                  {item.description && <p className="mt-3 text-sm leading-relaxed text-slate-600">{item.description}</p>}
                  <div className="mt-4 grid gap-4 sm:grid-cols-2">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Common concepts</p>
                      {(item.common_concepts || []).length ? (
                        <div className="mt-2 flex flex-wrap gap-1.5">
                          {item.common_concepts.map((c, j) => <Badge key={j} tone="teal">{c}</Badge>)}
                        </div>
                      ) : <p className="mt-1 text-sm text-slate-400">None reported.</p>}
                    </div>
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Key differences</p>
                      {(item.key_differences || []).length ? (
                        <ul className="mt-1.5 list-inside list-disc space-y-1 text-sm text-slate-600">
                          {item.key_differences.map((d, j) => <li key={j}>{d}</li>)}
                        </ul>
                      ) : <p className="mt-1 text-sm text-slate-400">None reported.</p>}
                    </div>
                  </div>
                  {item.provenance && (
                    <p className="mt-4 border-t border-slate-100 pt-3 text-xs text-slate-500">
                      <span className="font-semibold uppercase tracking-wide">Provenance:</span> {item.provenance}
                    </p>
                  )}
                </article>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
