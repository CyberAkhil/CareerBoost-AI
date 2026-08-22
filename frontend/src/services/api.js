import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 90000, // 90s for AI analysis
});

/**
 * Upload resume PDF — returns session ID, resume text, ATS score
 */
export async function uploadResume(file) {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await api.post('/api/resume/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

/**
 * Fetch list of supported companies
 */
export async function getCompanies() {
  const { data } = await api.get('/api/companies');
  return data;
}

/**
 * Run full RAG + LLM analysis
 */
export async function analyzeResume({ sessionId, resumeText, companyName, atsScore }) {
  const { data } = await api.post('/api/analyze', {
    session_id: sessionId,
    resume_text: resumeText,
    company_name: companyName,
    ats_score: atsScore ?? null,
  });
  return data;
}

export default api;
