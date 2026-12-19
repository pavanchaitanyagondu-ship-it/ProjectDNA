import axios from 'axios';

// Local-only: LLM + embeddings run via Ollama on this machine; no keys anywhere.
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({ baseURL: API_BASE_URL, timeout: 30000 });

export const getHealth = () => api.get('/api/health').then((r) => r.data);
export const analyze = (payload) => api.post('/api/analyze', payload).then((r) => r.data);
export const getStatus = (id) => api.get(`/api/analysis/${id}/status`).then((r) => r.data);
export const getAnalysis = (id) => api.get(`/api/analysis/${id}`).then((r) => r.data);
export const getHistory = () => api.get('/api/history').then((r) => r.data);
export const getPapers = (id) => api.get(`/api/analysis/${id}/papers`).then((r) => r.data);
export const getSimilarity = (id) => api.get(`/api/analysis/${id}/similarity`).then((r) => r.data);
export const getGaps = (id) => api.get(`/api/analysis/${id}/gaps`).then((r) => r.data);
export const getRecommendations = (id) => api.get(`/api/analysis/${id}/recommendations`).then((r) => r.data);
export const getGraph = (id) => api.get(`/api/analysis/${id}/graph`).then((r) => r.data);

export function apiErrorMessage(err, fallback = 'Something went wrong. Please try again.') {
  if (err?.response?.data?.detail) {
    const d = err.response.data.detail;
    return typeof d === 'string' ? d : JSON.stringify(d);
  }
  if (err?.code === 'ERR_NETWORK' || !err?.response) {
    return `Cannot reach the backend at ${API_BASE_URL}. Is it running?`;
  }
  return err?.message || fallback;
}

export default api;
