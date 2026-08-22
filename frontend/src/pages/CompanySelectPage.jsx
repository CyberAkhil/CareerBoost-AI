import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { getCompanies, analyzeResume } from '../services/api';
import './CompanySelectPage.css';

const DIFFICULTY_COLOR = { Easy: 'success', Medium: 'warning', Hard: 'danger' };

export default function CompanySelectPage() {
  const navigate = useNavigate();
  const { resumeText, sessionId, atsScore, setSelectedCompany, setAnalysisResults, setIsAnalyzing } = useApp();

  const [companies, setCompanies] = useState([]);
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!resumeText) { navigate('/upload'); return; }
    getCompanies()
      .then(setCompanies)
      .catch(() => setError('Could not load companies. Is the backend running?'))
      .finally(() => setLoading(false));
  }, []);

  const filtered = companies.filter(
    (c) =>
      c.name.toLowerCase().includes(search.toLowerCase()) ||
      c.roles.some((r) => r.toLowerCase().includes(search.toLowerCase()))
  );

  const handleAnalyze = async () => {
    if (!selected) return;
    setAnalyzing(true);
    setIsAnalyzing(true);
    setSelectedCompany(selected);
    navigate('/analyzing');

    try {
      const results = await analyzeResume({
        sessionId: sessionId || 'demo-session',
        resumeText,
        companyName: selected.name,
        atsScore,
      });
      setAnalysisResults(results);
      navigate('/results');
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
      navigate('/companies');
    } finally {
      setIsAnalyzing(false);
      setAnalyzing(false);
    }
  };

  return (
    <div className="company-page page-wrapper">
      <div className="company-glow" />
      <div className="container">
        <div className="company-header animate-fade-in">
          <div className="section-tag">Step 2 of 4</div>
          <h1 className="company-title">Select Target Company</h1>
          <p className="company-sub">
            Choose the company you're preparing for. We have curated data for each.
          </p>
        </div>

        {/* Search */}
        <div className="company-search-wrap animate-fade-in delay-100">
          <div className="search-box">
            <span className="search-icon">🔍</span>
            <input
              id="company-search"
              className="search-input"
              type="text"
              placeholder="Search companies or roles..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        {error && <div className="company-error animate-fade-in">{error}</div>}

        {loading ? (
          <div className="company-loading">
            <div className="company-spinner" />
            <p>Loading companies...</p>
          </div>
        ) : (
          <div className="company-grid animate-fade-in delay-200">
            {filtered.map((c) => (
              <button
                key={c.id}
                id={`company-${c.id}`}
                className={`company-card glass-card ${selected?.id === c.id ? 'selected' : ''}`}
                onClick={() => setSelected(c)}
              >
                <div className="card-header-row">
                  <div className="company-logo" style={{ background: `${c.color}22`, borderColor: `${c.color}44` }}>
                    <span style={{ color: c.color }}>{c.logo_initial}</span>
                  </div>
                  <div className={`badge badge-${DIFFICULTY_COLOR[c.difficulty]}`}>
                    {c.difficulty}
                  </div>
                </div>

                <h3 className="company-name">{c.name}</h3>
                <p className="company-pkg">💰 {c.avg_package_lpa}</p>

                <div className="company-roles">
                  {c.roles.slice(0, 3).map((r) => (
                    <span key={r} className="role-tag">{r}</span>
                  ))}
                </div>

                <div className="company-meta">
                  <span>🔄 {c.rounds} rounds</span>
                  <span>⚡ {c.required_skills.slice(0, 2).join(', ')}...</span>
                </div>

                {selected?.id === c.id && (
                  <div className="selected-indicator">✓ Selected</div>
                )}
              </button>
            ))}
          </div>
        )}

        {selected && (
          <div className="company-actions animate-scale-in">
            <div className="selected-company-preview glass-card">
              <div className="preview-left">
                <div className="company-logo sm" style={{ background: `${selected.color}22`, borderColor: `${selected.color}44` }}>
                  <span style={{ color: selected.color }}>{selected.logo_initial}</span>
                </div>
                <div>
                  <p className="preview-name">{selected.name}</p>
                  <p className="preview-roles">{selected.roles.join(' · ')}</p>
                </div>
              </div>
              <button
                id="btn-analyze"
                className="btn btn-primary btn-lg"
                onClick={handleAnalyze}
                disabled={analyzing}
              >
                {analyzing ? '⏳ Analyzing...' : 'Analyze My Resume →'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
