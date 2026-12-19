import { useEffect, useState } from 'react';
import { NavLink, Outlet, useParams } from 'react-router-dom';
import { Dna, LayoutDashboard, PlusCircle, History, BookOpen, Scale, SearchCheck, Lightbulb, Network, Activity } from 'lucide-react';
import { getHealth } from '../services/api';

const navClass = ({ isActive }) =>
  `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
    isActive ? 'bg-teal2-600 text-white' : 'text-slate-300 hover:bg-navy-800 hover:text-white'
  }`;

export default function Layout() {
  const { id } = useParams();
  const [health, setHealth] = useState(null);
  const [healthError, setHealthError] = useState(false);

  useEffect(() => {
    let alive = true;
    const check = () =>
      getHealth()
        .then((h) => { if (alive) { setHealth(h); setHealthError(false); } })
        .catch(() => { if (alive) { setHealth(null); setHealthError(true); } });
    check();
    const t = setInterval(check, 30000);
    return () => { alive = false; clearInterval(t); };
  }, []);

  const analysisLinks = id
    ? [
        { to: `/analysis/${id}/execution`, label: 'Agent Execution', icon: Activity },
        { to: `/analysis/${id}/results`, label: 'Research Results', icon: BookOpen },
        { to: `/analysis/${id}/similarity`, label: 'Similarity', icon: Scale },
        { to: `/analysis/${id}/gaps`, label: 'Research Gaps', icon: SearchCheck },
        { to: `/analysis/${id}/recommendations`, label: 'Recommendations', icon: Lightbulb },
        { to: `/analysis/${id}/graph`, label: 'Knowledge Graph', icon: Network },
      ]
    : [];

  return (
    <div className="flex min-h-screen">
      <aside className="fixed inset-y-0 left-0 hidden w-64 flex-col bg-navy-950 md:flex">
        <div className="flex items-center gap-3 px-5 py-5">
          <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-teal2-600 text-white"><Dna size={22} /></span>
          <div>
            <p className="text-lg font-semibold leading-tight text-white">ProjectDNA</p>
            <p className="text-xs text-slate-400">Novelty &amp; Gap Analysis</p>
          </div>
        </div>
        <nav className="flex-1 space-y-1 overflow-y-auto px-3 pb-4">
          <NavLink to="/" end className={navClass}><LayoutDashboard size={17} /> Dashboard</NavLink>
          <NavLink to="/new" className={navClass}><PlusCircle size={17} /> New Analysis</NavLink>
          <NavLink to="/history" className={navClass}><History size={17} /> History</NavLink>
          {analysisLinks.length > 0 && (
            <>
              <p className="px-3 pb-1 pt-5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">Current Analysis</p>
              {analysisLinks.map(({ to, label, icon: Icon }) => (
                <NavLink key={to} to={to} className={navClass}><Icon size={17} /> {label}</NavLink>
              ))}
            </>
          )}
        </nav>
        <div className="border-t border-navy-800 px-5 py-4 text-xs text-slate-400">
          {health ? (
            <div className="space-y-1">
              <p className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-emerald-400" /> Backend: {health.status}</p>
              <p>Ollama: {health.ollama?.reachable ? 'running (local)' : 'not reachable'}</p>
              <p>Chat model: {health.ollama?.active_chat_model || 'none — fallback'}</p>
              <p>Embed model: {health.ollama?.active_embed_model || 'none — lexical'}</p>
              <p>Vector backend: {health.vector_backend || '—'}</p>
            </div>
          ) : (
            <p className="flex items-center gap-2">
              <span className={`h-2 w-2 rounded-full ${healthError ? 'bg-red-400' : 'bg-amber-400'}`} />
              {healthError ? 'Backend unreachable' : 'Checking backend…'}
            </p>
          )}
          <p className="mt-3 text-slate-500">M.Tech Dissertation · Mid Review 1</p>
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col md:pl-64">
        <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/95 px-4 py-3 backdrop-blur md:hidden">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-teal2-600 text-white"><Dna size={18} /></span>
            <span className="font-semibold text-navy-900">ProjectDNA</span>
            <span className={`ml-auto h-2.5 w-2.5 rounded-full ${health ? 'bg-emerald-500' : 'bg-red-400'}`} title={health ? 'Backend online' : 'Backend unreachable'} />
          </div>
          <nav className="mt-3 flex gap-2 overflow-x-auto pb-1 text-sm">
            {[['/', 'Dashboard'], ['/new', 'New'], ['/history', 'History'],
              ...(id ? [[`/analysis/${id}/execution`, 'Agents'], [`/analysis/${id}/results`, 'Papers'], [`/analysis/${id}/similarity`, 'Similarity'], [`/analysis/${id}/gaps`, 'Gaps'], [`/analysis/${id}/recommendations`, 'Recommendations'], [`/analysis/${id}/graph`, 'Graph']] : []),
            ].map(([to, label]) => (
              <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => `whitespace-nowrap rounded-full px-3 py-1.5 font-medium ${isActive ? 'bg-teal2-600 text-white' : 'bg-slate-100 text-slate-600'}`}>{label}</NavLink>
            ))}
          </nav>
        </header>
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </main>
        <footer className="px-6 pb-6 text-center text-xs text-slate-400">
          ProjectDNA — evidence-linked research gap analysis. Similarity scores indicate conceptual overlap, not plagiarism.
        </footer>
      </div>
    </div>
  );
}
