import { AlertTriangle, Inbox, Loader2 } from 'lucide-react';

const STATUS_STYLES = {
  completed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  running: 'bg-sky-50 text-sky-700 border-sky-200',
  pending: 'bg-slate-50 text-slate-600 border-slate-200',
  partial: 'bg-amber-50 text-amber-700 border-amber-200',
  failed: 'bg-red-50 text-red-700 border-red-200',
};

export function StatusBadge({ status }) {
  const s = (status || 'pending').toLowerCase();
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium capitalize ${STATUS_STYLES[s] || STATUS_STYLES.pending}`}>
      {s === 'running' && <Loader2 size={12} className="animate-spin" />}
      {s}
    </span>
  );
}

export function Badge({ children, tone = 'slate' }) {
  const tones = {
    slate: 'bg-slate-100 text-slate-700 border-slate-200',
    teal: 'bg-teal2-50 text-teal2-700 border-teal2-100',
    navy: 'bg-navy-50 text-navy-700 border-navy-100',
    amber: 'bg-amber-50 text-amber-800 border-amber-200',
    emerald: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    violet: 'bg-violet-50 text-violet-700 border-violet-200',
  };
  return <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${tones[tone] || tones.slate}`}>{children}</span>;
}

export function Loading({ text = 'Loading…' }) {
  return (
    <div className="card flex items-center justify-center gap-3 p-12 text-slate-500">
      <Loader2 className="animate-spin text-teal2-600" size={22} /> {text}
    </div>
  );
}

export function EmptyState({ title, message }) {
  return (
    <div className="card flex flex-col items-center gap-2 p-12 text-center">
      <Inbox size={32} className="text-slate-300" />
      <p className="font-medium text-navy-800">{title}</p>
      {message && <p className="max-w-md text-sm text-slate-500">{message}</p>}
    </div>
  );
}

export function ErrorState({ message }) {
  return (
    <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
      <AlertTriangle size={18} className="mt-0.5 shrink-0" />
      <p>{message}</p>
    </div>
  );
}

export function DataNotice({ notice }) {
  if (!notice) return null;
  return (
    <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
      <AlertTriangle size={18} className="mt-0.5 shrink-0" />
      <div>
        <p className="font-medium">Data notice</p>
        <p className="mt-0.5">{notice}</p>
      </div>
    </div>
  );
}

export function PageHeader({ title, subtitle, action }) {
  return (
    <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">{title}</h1>
        {subtitle && <p className="mt-1 max-w-2xl text-sm text-slate-500">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}

export function formatDate(value) {
  if (!value) return '—';
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? String(value) : d.toLocaleString();
}
