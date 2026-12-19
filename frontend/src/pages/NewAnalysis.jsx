import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FlaskConical, Play } from 'lucide-react';
import { analyze, apiErrorMessage } from '../services/api';
import { ErrorState, PageHeader } from '../components/ui';

const SAMPLE = {
  title: 'AI-Powered Crop Disease Detection Using Deep Learning',
  description:
    'Develop an intelligent application that identifies crop diseases from plant leaf images using deep learning and provides suitable recommendations for farmers. The system should support low-cost mobile deployment and handle varying lighting conditions.',
  domain: 'Agriculture / Computer Vision',
  preferred_technologies: 'Python, TensorFlow / PyTorch, React, FastAPI',
  constraints: 'Low-cost mobile deployment; varying lighting conditions; limited labelled training data.',
};

const EMPTY = { title: '', description: '', domain: '', preferred_technologies: '', constraints: '' };

export default function NewAnalysis() {
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY);
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const set = (field) => (e) => {
    setForm((f) => ({ ...f, [field]: e.target.value }));
    setErrors((err) => ({ ...err, [field]: undefined }));
  };

  const validate = () => {
    const errs = {};
    if (!form.title.trim()) errs.title = 'Project title is required.';
    else if (form.title.trim().length < 8) errs.title = 'Title should be at least 8 characters.';
    if (!form.description.trim()) errs.description = 'Project description is required.';
    else if (form.description.trim().length < 40) errs.description = 'Please describe the project in at least 40 characters so agents have enough context.';
    if (!form.domain.trim()) errs.domain = 'Domain is required (e.g. Healthcare, Agriculture, Education).';
    return errs;
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    const errs = validate();
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;
    setSubmitting(true);
    setSubmitError(null);
    try {
      const payload = {
        title: form.title.trim(),
        description: form.description.trim(),
        domain: form.domain.trim(),
        preferred_technologies: form.preferred_technologies.trim(),
        constraints: form.constraints.trim(),
      };
      const { workflow_id } = await analyze(payload);
      navigate(`/analysis/${workflow_id}/execution`);
    } catch (err) {
      setSubmitError(apiErrorMessage(err, 'Could not start the analysis.'));
      setSubmitting(false);
    }
  };

  const fieldError = (f) => errors[f] && <p className="mt-1.5 text-sm text-red-600">{errors[f]}</p>;

  return (
    <div>
      <PageHeader
        title="New Analysis"
        subtitle="Describe the proposed project. The agents will search related literature, compare similar work, and identify research gaps and technology options."
        action={
          <button type="button" className="btn-secondary" onClick={() => { setForm(SAMPLE); setErrors({}); }}>
            <FlaskConical size={16} /> Load sample project
          </button>
        }
      />
      <form onSubmit={onSubmit} className="card space-y-5 p-6" noValidate>
        {submitError && <ErrorState message={submitError} />}
        <div>
          <label className="label" htmlFor="title">Project title *</label>
          <input id="title" className="input" value={form.title} onChange={set('title')} placeholder="e.g. AI-Powered Crop Disease Detection Using Deep Learning" />
          {fieldError('title')}
        </div>
        <div>
          <label className="label" htmlFor="description">Project description *</label>
          <textarea id="description" rows={5} className="input resize-y" value={form.description} onChange={set('description')}
            placeholder="What will the system do, who is it for, and what problem does it solve?" />
          <p className="mt-1 text-right text-xs text-slate-400">{form.description.trim().length} characters</p>
          {fieldError('description')}
        </div>
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="label" htmlFor="domain">Domain *</label>
            <input id="domain" className="input" value={form.domain} onChange={set('domain')} placeholder="e.g. Agriculture / Computer Vision" />
            {fieldError('domain')}
          </div>
          <div>
            <label className="label" htmlFor="tech">Preferred technologies</label>
            <input id="tech" className="input" value={form.preferred_technologies} onChange={set('preferred_technologies')} placeholder="e.g. Python, PyTorch, React (optional)" />
          </div>
        </div>
        <div>
          <label className="label" htmlFor="constraints">Constraints</label>
          <textarea id="constraints" rows={3} className="input resize-y" value={form.constraints} onChange={set('constraints')}
            placeholder="Budget, hardware, deployment, data or time constraints (optional)" />
        </div>
        <div className="flex flex-wrap items-center gap-3 border-t border-slate-100 pt-5">
          <button type="submit" className="btn-primary" disabled={submitting}>
            <Play size={16} /> {submitting ? 'Starting analysis…' : 'Start Analysis'}
          </button>
          <button type="button" className="btn-secondary" disabled={submitting} onClick={() => { setForm(EMPTY); setErrors({}); }}>Clear</button>
          <p className="text-xs text-slate-400">Analysis runs on the backend; you will be taken to live agent execution.</p>
        </div>
      </form>
    </div>
  );
}
