import { useMemo, useState } from 'react';
import { useParams } from 'react-router-dom';
import ReactFlow, { Background, Controls, MiniMap } from 'reactflow';
import 'reactflow/dist/style.css';
import { X } from 'lucide-react';
import { apiErrorMessage } from '../services/api';
import { AnalysisHeader, useAnalysis } from '../components/AnalysisHeader';
import { Badge, EmptyState, ErrorState, Loading, PageHeader } from '../components/ui';

export const NODE_COLORS = {
  project: '#0a2133',
  paper: '#0f766e',
  author: '#7c3aed',
  topic: '#2563eb',
  technology: '#d97706',
};
const colorFor = (type) => NODE_COLORS[(type || '').toLowerCase()] || '#64748b';
const TYPE_ORDER = ['project', 'paper', 'author', 'topic', 'technology'];

export default function KnowledgeGraph() {
  const { id } = useParams();
  const { report, error, loading } = useAnalysis(id);
  const [selected, setSelected] = useState(null);

  const graph = report?.graph || { nodes: [], edges: [] };

  const { nodes, edges } = useMemo(() => {
    const rawNodes = graph.nodes || [];
    // Deterministic column layout by node type so the graph is readable without a physics engine.
    const byType = {};
    rawNodes.forEach((n) => {
      const t = (n.type || 'other').toLowerCase();
      (byType[t] = byType[t] || []).push(n);
    });
    const types = [...TYPE_ORDER.filter((t) => byType[t]), ...Object.keys(byType).filter((t) => !TYPE_ORDER.includes(t))];
    const flowNodes = [];
    types.forEach((type, col) => {
      byType[type].forEach((n, row) => {
        flowNodes.push({
          id: String(n.id),
          position: { x: col * 280, y: row * 110 + (type === 'project' ? 160 : 0) },
          data: { label: n.label, type: n.type },
          style: {
            background: colorFor(n.type),
            color: '#fff',
            border: 'none',
            borderRadius: 10,
            padding: '10px 14px',
            fontSize: 12,
            fontWeight: 500,
            width: 220,
            textAlign: 'center',
          },
        });
      });
    });
    const flowEdges = (graph.edges || []).map((e, i) => ({
      id: String(e.id ?? `e-${i}`),
      source: String(e.source),
      target: String(e.target),
      label: e.label,
      animated: false,
      style: e.inferred
        ? { stroke: '#94a3b8', strokeDasharray: '6 4' }
        : { stroke: '#0f766e' },
      labelStyle: { fontSize: 11, fill: '#475569' },
      labelBgStyle: { fill: '#ffffff', fillOpacity: 0.85 },
    }));
    return { nodes: flowNodes, edges: flowEdges };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [report]);

  if (loading) return <Loading text="Loading knowledge graph…" />;
  if (error) return <ErrorState message={apiErrorMessage(error)} />;

  const labelById = Object.fromEntries((graph.nodes || []).map((n) => [String(n.id), n]));
  const connections = selected
    ? (graph.edges || []).filter((e) => String(e.source) === String(selected.id) || String(e.target) === String(selected.id))
    : [];

  return (
    <div>
      <AnalysisHeader report={report} />
      <PageHeader
        title="Knowledge Graph"
        subtitle="Relationships between the project, papers, authors, topics and technologies. Drag to pan, scroll to zoom, click a node for details. Dashed edges are inferred relationships."
      />

      <div className="mb-4 flex flex-wrap gap-4 text-xs text-slate-600">
        {Object.entries(NODE_COLORS).map(([type, color]) => (
          <span key={type} className="flex items-center gap-1.5 capitalize">
            <span className="h-3 w-3 rounded" style={{ background: color }} /> {type}
          </span>
        ))}
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-6 border-t-2 border-dashed border-slate-400" /> Inferred edge
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-6 border-t-2 border-teal2-600" /> Direct edge
        </span>
      </div>

      {nodes.length === 0 ? (
        <EmptyState title="No graph data" message="The Knowledge Graph Builder did not return nodes for this analysis." />
      ) : (
        <div className="grid gap-5 lg:grid-cols-3">
          <div className="card overflow-hidden lg:col-span-2" style={{ height: 560 }}>
            <ReactFlow
              nodes={nodes}
              edges={edges}
              fitView
              onNodeClick={(_, node) => setSelected(labelById[node.id] || { id: node.id, label: node.data.label, type: node.data.type })}
              onPaneClick={() => setSelected(null)}
            >
              <Background gap={18} color="#e2e8f0" />
              <Controls />
              <MiniMap nodeColor={(n) => colorFor(n.data?.type)} pannable zoomable />
            </ReactFlow>
          </div>

          <aside className="card h-fit p-5">
            {selected ? (
              <>
                <div className="flex items-start justify-between gap-2">
                  <h3 className="font-semibold leading-snug text-navy-900">{selected.label}</h3>
                  <button type="button" aria-label="Close details" onClick={() => setSelected(null)} className="text-slate-400 hover:text-slate-600">
                    <X size={17} />
                  </button>
                </div>
                <div className="mt-3 flex flex-wrap gap-2">
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-slate-200 px-2.5 py-0.5 text-xs font-medium capitalize">
                    <span className="h-2.5 w-2.5 rounded-full" style={{ background: colorFor(selected.type) }} />
                    {selected.type || 'node'}
                  </span>
                  <Badge>ID: {selected.id}</Badge>
                </div>
                <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-slate-400">
                  Connections ({connections.length})
                </p>
                {connections.length === 0 ? (
                  <p className="mt-2 text-sm text-slate-500">No edges connect to this node.</p>
                ) : (
                  <ul className="mt-2 space-y-2 text-sm text-slate-600">
                    {connections.map((e, i) => {
                      const outgoing = String(e.source) === String(selected.id);
                      const other = labelById[String(outgoing ? e.target : e.source)];
                      return (
                        <li key={e.id ?? i} className="rounded-lg bg-slate-50 p-3">
                          <span className="text-slate-400">{outgoing ? '→' : '←'}</span>{' '}
                          <span className="font-medium text-navy-800">{other?.label || (outgoing ? e.target : e.source)}</span>
                          {e.label && <span className="block text-xs text-slate-500">{e.label}{e.inferred ? ' · inferred' : ''}</span>}
                        </li>
                      );
                    })}
                  </ul>
                )}
              </>
            ) : (
              <div className="text-sm text-slate-500">
                <p className="font-medium text-navy-800">Node details</p>
                <p className="mt-1">Click any node in the graph to see its type and connections here.</p>
                <p className="mt-3">{nodes.length} nodes · {edges.length} edges</p>
              </div>
            )}
          </aside>
        </div>
      )}
    </div>
  );
}
