import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import './ResultsPage.css';

// ── Sub-components ────────────────────────────────────────────

function ScoreRing({ score, label, size = 140, color = 'primary' }) {
  const r = 54;
  const circ = 2 * Math.PI * r;
  const offset = circ - (circ * score) / 100;

  return (
    <div className="score-ring-wrap" style={{ width: size, height: size }}>
      <svg viewBox="0 0 120 120" width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx="60" cy="60" r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="8" />
        <circle
          cx="60" cy="60" r={r}
          fill="none"
          stroke={color === 'accent' ? '#06b6d4' : '#7c3aed'}
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          style={{ filter: `drop-shadow(0 0 8px ${color === 'accent' ? 'rgba(6,182,212,0.5)' : 'rgba(124,58,237,0.5)'})`  }}
        />
      </svg>
      <div className="ring-inner">
        <span className="ring-score">{score}</span>
        <span className="ring-percent">%</span>
        <span className="ring-label">{label}</span>
      </div>
    </div>
  );
}

function SkillChip({ skill, type }) {
  return (
    <span className={`skill-chip ${type}`}>
      {type === 'matched' ? '✓' : '✗'} {skill}
    </span>
  );
}

function ProbabilityBadge({ prob }) {
  const map = { High: 'success', Medium: 'warning', Low: 'danger' };
  const icons = { High: '🚀', Medium: '📈', Low: '📉' };
  return (
    <div className={`prob-badge badge-${map[prob]}`}>
      {icons[prob]} Shortlisting Probability: <strong>{prob}</strong>
    </div>
  );
}

// ── Tab 1: Resume Score ───────────────────────────────────────
function ResumeScoreTab({ data }) {
  const [animate, setAnimate] = useState(false);
  useEffect(() => { setTimeout(() => setAnimate(true), 100); }, []);

  return (
    <div className="tab-content">
      {/* Score rings */}
      <div className="score-rings-row">
        <div className="score-ring-card glass-card">
          {animate && <ScoreRing score={data.resume_score} label="Resume Match" />}
          <p className="score-card-label">Overall Match Score</p>
          <p className="score-card-sub">Against {data.company_name}'s requirements</p>
        </div>
        <div className="score-ring-card glass-card">
          {animate && <ScoreRing score={data.ats_score} label="ATS Score" color="accent" />}
          <p className="score-card-label">ATS Compatibility</p>
          <p className="score-card-sub">Formatting & parsing quality</p>
        </div>
        <div className="score-summary-card glass-card">
          <ProbabilityBadge prob={data.shortlisting_probability} />
          <div className="summary-info">
            <p className="summary-role">🎯 Target Role</p>
            <p className="summary-role-val">{data.target_role}</p>
          </div>
          <div className="divider" />
          <p className="summary-section-title">💡 Suggestions</p>
          <ul className="suggestions-list">
            {data.suggestions?.map((s, i) => (
              <li key={i} className="suggestion-item">→ {s}</li>
            ))}
          </ul>
        </div>
      </div>

      {/* Skills */}
      <div className="skills-section">
        <div className="skills-col glass-card">
          <h3 className="skills-title matched-title">✅ Matched Skills</h3>
          <div className="chips-wrap">
            {data.matched_skills?.map((s) => <SkillChip key={s} skill={s} type="matched" />)}
          </div>
        </div>
        <div className="skills-col glass-card">
          <h3 className="skills-title missing-title">❌ Missing Skills</h3>
          <div className="chips-wrap">
            {data.missing_skills?.map((s) => <SkillChip key={s} skill={s} type="missing" />)}
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Tab 2: Interview Q&A ──────────────────────────────────────
function InterviewTab({ questions }) {
  const [filter, setFilter] = useState('All');
  const [expanded, setExpanded] = useState(null);

  const types = ['All', ...new Set(questions.map((q) => q.type))];
  const filtered = filter === 'All' ? questions : questions.filter((q) => q.type === filter);

  const diffColor = { Easy: 'success', Medium: 'warning', Hard: 'danger' };

  return (
    <div className="tab-content">
      <div className="filter-row">
        {types.map((t) => (
          <button
            key={t}
            className={`filter-btn ${filter === t ? 'active' : ''}`}
            onClick={() => setFilter(t)}
          >
            {t}
          </button>
        ))}
      </div>

      <div className="qa-list">
        {filtered.map((q, i) => (
          <div
            key={i}
            className={`qa-card glass-card ${expanded === i ? 'open' : ''}`}
          >
            <button className="qa-header" onClick={() => setExpanded(expanded === i ? null : i)}>
              <div className="qa-meta-row">
                <span className={`badge badge-${diffColor[q.difficulty]}`}>{q.difficulty}</span>
                <span className="badge badge-primary">{q.type}</span>
              </div>
              <p className="qa-question">{q.question}</p>
              <span className="qa-chevron">{expanded === i ? '▲' : '▼'}</span>
            </button>
            {expanded === i && (
              <div className="qa-answer animate-fade-in">
                <div className="answer-label">Model Answer</div>
                <p className="answer-text">{q.answer}</p>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

// ── Tab 3: Reviews ────────────────────────────────────────────
function ReviewsTab({ reviews, company }) {
  if (!reviews) return <div className="tab-content"><p>No review data available.</p></div>;

  const diffColor = { Easy: 'success', Medium: 'warning', Hard: 'danger' };

  return (
    <div className="tab-content">
      <div className="reviews-grid">
        {/* Summary card */}
        <div className="review-main glass-card">
          <div className="review-header">
            <h3 className="review-company">{company} Interview Experience</h3>
            <span className={`badge badge-${diffColor[reviews.difficulty]}`}>
              {reviews.difficulty} Difficulty
            </span>
          </div>

          <div className="review-stats-row">
            <div className="review-stat">
              <span className="rstat-val">{reviews.rounds}</span>
              <span className="rstat-label">Interview Rounds</span>
            </div>
            <div className="review-stat">
              <span className="rstat-val">{reviews.avg_duration_days}</span>
              <span className="rstat-label">Avg. Days</span>
            </div>
            <div className="review-stat">
              <span className="rstat-val">{reviews.difficulty}</span>
              <span className="rstat-label">Difficulty</span>
            </div>
          </div>

          <div className="divider" />

          <p className="review-summary">{reviews.summary}</p>
        </div>

        {/* Key Topics */}
        <div className="review-side glass-card">
          <h4 className="side-title">🎯 Key Topics to Prepare</h4>
          <div className="chips-wrap">
            {reviews.key_topics?.map((t) => (
              <span key={t} className="topic-chip">{t}</span>
            ))}
          </div>

          <div className="divider" />

          <h4 className="side-title">💡 Pro Tips from Past Candidates</h4>
          <ul className="tips-list">
            {reviews.tips?.map((tip, i) => (
              <li key={i} className="tip-item">
                <span className="tip-num">{i + 1}</span>
                <span>{tip}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

// ── Tab 4: Roadmap ────────────────────────────────────────────
function RoadmapTab({ roadmap }) {
  const [expanded, setExpanded] = useState(0);
  const [checked, setChecked] = useState(() => {
    try { return JSON.parse(localStorage.getItem('roadmap_checked') || '{}'); }
    catch { return {}; }
  });

  const toggleCheck = (weekIdx, taskIdx) => {
    const key = `${weekIdx}-${taskIdx}`;
    const next = { ...checked, [key]: !checked[key] };
    setChecked(next);
    localStorage.setItem('roadmap_checked', JSON.stringify(next));
  };

  return (
    <div className="tab-content">
      <div className="roadmap-timeline">
        {roadmap?.map((week, wi) => {
          const weekChecked = week.tasks.filter((_, ti) => checked[`${wi}-${ti}`]).length;
          const pct = Math.round((weekChecked / week.tasks.length) * 100);
          return (
            <div key={wi} className={`roadmap-week ${expanded === wi ? 'open' : ''}`}>
              <button className="week-header" onClick={() => setExpanded(expanded === wi ? -1 : wi)}>
                <div className="week-num-badge">{String(week.week).padStart(2, '0')}</div>
                <div className="week-info">
                  <p className="week-title">{week.title}</p>
                  <p className="week-focus">{week.focus_area}</p>
                </div>
                <div className="week-right">
                  <div className="week-progress-wrap">
                    <div className="week-progress-bar">
                      <div className="week-progress-fill" style={{ width: `${pct}%` }} />
                    </div>
                    <span className="week-pct">{pct}%</span>
                  </div>
                  <span className="week-chevron">{expanded === wi ? '▲' : '▼'}</span>
                </div>
              </button>

              {expanded === wi && (
                <div className="week-body animate-fade-in">
                  <div className="week-tasks-section">
                    <h4 className="week-section-title">📋 Daily Tasks</h4>
                    <ul className="task-list">
                      {week.tasks.map((task, ti) => (
                        <li key={ti} className={`task-item ${checked[`${wi}-${ti}`] ? 'done' : ''}`}>
                          <input
                            type="checkbox"
                            id={`task-${wi}-${ti}`}
                            checked={!!checked[`${wi}-${ti}`]}
                            onChange={() => toggleCheck(wi, ti)}
                            className="task-checkbox"
                          />
                          <label htmlFor={`task-${wi}-${ti}`} className="task-label">{task}</label>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="week-resources-section">
                    <h4 className="week-section-title">📚 Resources</h4>
                    <ul className="resource-list">
                      {week.resources.map((res, ri) => (
                        <li key={ri} className="resource-item">🔗 {res}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ── Main Results Page ─────────────────────────────────────────
const TABS = [
  { id: 'score', label: '📊 Resume Score' },
  { id: 'qa', label: '💬 Interview Q&A' },
  { id: 'reviews', label: '⭐ Reviews' },
  { id: 'roadmap', label: '🗺️ Roadmap' },
];

export default function ResultsPage() {
  const navigate = useNavigate();
  const { analysisResults, selectedCompany, reset } = useApp();
  const [activeTab, setActiveTab] = useState('score');

  useEffect(() => {
    if (!analysisResults) navigate('/upload');
  }, []);

  if (!analysisResults) return null;

  return (
    <div className="results-page page-wrapper">
      {/* Header */}
      <div className="results-header">
        <div className="container">
          <div className="results-hero animate-fade-in-down">
            <div>
              <div className="section-tag">Analysis Complete ✓</div>
              <h1 className="results-title">
                Your <span className="text-gradient">{selectedCompany?.name}</span> Report
              </h1>
              <p className="results-sub">
                Target Role: <strong>{analysisResults.target_role}</strong>
              </p>
            </div>
            <div className="results-score-peek">
              <ScoreRing score={analysisResults.resume_score} label="Match" size={100} />
              <ScoreRing score={analysisResults.ats_score} label="ATS" size={100} color="accent" />
            </div>
          </div>

          {/* Tabs */}
          <div className="results-tabs" role="tablist">
            {TABS.map((t) => (
              <button
                key={t.id}
                id={`tab-${t.id}`}
                role="tab"
                aria-selected={activeTab === t.id}
                className={`tab-btn ${activeTab === t.id ? 'active' : ''}`}
                onClick={() => setActiveTab(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Tab Content */}
      <div className="results-body">
        <div className="container">
          {activeTab === 'score' && <ResumeScoreTab data={analysisResults} />}
          {activeTab === 'qa' && <InterviewTab questions={analysisResults.interview_questions || []} />}
          {activeTab === 'reviews' && (
            <ReviewsTab
              reviews={analysisResults.reviews_summary}
              company={analysisResults.company_name}
            />
          )}
          {activeTab === 'roadmap' && <RoadmapTab roadmap={analysisResults.roadmap || []} />}
        </div>
      </div>

      {/* Footer actions */}
      <div className="results-footer">
        <div className="container">
          <button className="btn btn-outline" onClick={() => { reset(); navigate('/'); }}>
            ← Start New Analysis
          </button>
          <button
            className="btn btn-primary"
            onClick={() => navigate('/companies')}
          >
            Try Another Company →
          </button>
        </div>
      </div>
    </div>
  );
}
