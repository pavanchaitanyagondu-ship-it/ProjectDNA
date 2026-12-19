import { useState } from 'react';
import { useParams } from 'react-router-dom';
import { ExternalLink, Quote } from 'lucide-react';
import { apiErrorMessage } from '../services/api';
import { AnalysisHeader, useAnalysis } from '../components/AnalysisHeader';
import { Badge, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui';

function SourceBadge({ source }) {
  const s = (source || '').toLowerCase();
  if (s.includes('cache') || s.includes('sample')) return <Badge tone="amber">Cached / sample data</Badge>;
  if (s) return <Badge tone="emerald">Live · {source}</Badge>;
  return <Badge>Source not stated</Badge>;
}

export default function ResearchResults() {
  const { id } = useParams();
  const { report, error, loading } = useAnalysis(id);
  const [expanded, setExpanded] = useState({});

  if (loading) return <Loading text="Loading research results…" />;
  if (error) return <ErrorState message={apiErrorMessage(error)} />;

  const papers = report?.papers || [];

  return (
    <div>
      <AnalysisHeader report={report} />
      <PageHeader title="Research Results" subtitle={`${papers.length} related paper${papers.length === 1 ? '' : 's'} found for this project.`} />
      {papers.length === 0 ? (
        <EmptyState title="No papers returned" message="The Research Agent did not return papers for this analysis. Check the agent execution page and data notice for details." />
      ) : (
        <div className="grid gap-5 lg:grid-cols-2">
          {papers.map((paper, i) => {
            const key = paper.id || paper.openalex_id || i;
            const showAbstract = expanded[key];
            return (
              <article key={key} className="card flex flex-col p-5">
                <div className="flex flex-wrap items-center gap-2">
                  <SourceBadge source={paper.source} />
                  {paper.year && <Badge tone="navy">{paper.year}</Badge>}
                  {paper.open_access && <Badge tone="teal">Open access</Badge>}
                  <span className="ml-auto inline-flex items-center gap-1 text-xs text-slate-500">
                    <Quote size={13} /> {paper.citation_count ?? 0} citations
                  </span>
                </div>
                <h3 className="mt-3 font-semibold leading-snug text-navy-900">{paper.title}</h3>
                {(paper.authors || []).length > 0 && (
                  <p className="mt-1 text-sm text-slate-500">{paper.authors.join(', ')}</p>
                )}
                {paper.summary && <p className="mt-3 text-sm leading-relaxed text-slate-700">{paper.summary}</p>}
                {paper.abstract && (
                  <div className="mt-2">
                    {showAbstract && <p className="text-sm leading-relaxed text-slate-500">{paper.abstract}</p>}
                    <button type="button" className="mt-1 text-sm font-medium text-teal2-700 hover:underline"
                      onClick={() => setExpanded((e) => ({ ...e, [key]: !e[key] }))}>
                      {showAbstract ? 'Hide abstract' : 'Show abstract'}
                    </button>
                  </div>
                )}
                {(paper.topics || []).length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {paper.topics.map((t, j) => <Badge key={j}>{typeof t === 'string' ? t : t.display_name || t.name || JSON.stringify(t)}</Badge>)}
                  </div>
                )}
                <div className="mt-4 flex flex-wrap gap-4 border-t border-slate-100 pt-3 text-sm">
                  {paper.doi && (
                    <a className="inline-flex items-center gap-1 font-medium text-teal2-700 hover:underline"
                      href={paper.doi.startsWith('http') ? paper.doi : `https://doi.org/${paper.doi}`} target="_blank" rel="noreferrer">
                      DOI <ExternalLink size={13} />
                    </a>
                  )}
                  {paper.source_url && (
                    <a className="inline-flex items-center gap-1 font-medium text-teal2-700 hover:underline" href={paper.source_url} target="_blank" rel="noreferrer">
                      Source <ExternalLink size={13} />
                    </a>
                  )}
                  {paper.id && <span className="ml-auto text-xs text-slate-400">ID: {paper.id}</span>}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
