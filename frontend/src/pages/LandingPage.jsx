import './LandingPage.css';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';

const stats = [
  { value: '500+', label: 'Companies Covered' },
  { value: '10K+', label: 'Students Helped' },
  { value: '6-Week', label: 'Structured Roadmap' },
  { value: '98%', label: 'Satisfaction Rate' },
];

const features = [
  {
    icon: '📊',
    title: 'Resume Score',
    desc: 'AI-powered match score against company-specific requirements with detailed breakdown.',
  },
  {
    icon: '🎯',
    title: 'ATS Compatibility',
    desc: 'Checks your resume formatting against Applicant Tracking System standards.',
  },
  {
    icon: '🔍',
    title: 'Skill Gap Analysis',
    desc: 'Pinpoints exactly which skills you have and which you need to land the role.',
  },
  {
    icon: '💬',
    title: 'Interview Questions',
    desc: 'Company-specific technical, HR, and system design questions with model answers.',
  },
  {
    icon: '⭐',
    title: 'Candidate Reviews',
    desc: 'Summarized real interview experiences and difficulty insights from past candidates.',
  },
  {
    icon: '🗺️',
    title: 'Learning Roadmap',
    desc: 'A structured week-wise plan tailored to your gaps and the company\'s requirements.',
  },
];

const companies = ['Google', 'Microsoft', 'Amazon', 'TCS', 'Infosys', 'Wipro', 'Accenture', 'Deloitte', 'Goldman Sachs', 'Cognizant'];

export default function LandingPage() {
  const navigate = useNavigate();
  const { reset } = useApp();

  const handleStart = () => {
    reset();
    navigate('/upload');
  };

  return (
    <div className="landing page-wrapper">
      {/* ── Hero ──────────────────────────────────────────────── */}
      <section className="hero">
        <div className="hero-glow" />
        <div className="hero-glow-2" />
        <div className="container">
          <div className="hero-badge animate-fade-in-down">
            <span className="badge-dot" />
            AI-Powered · RAG + Gemini · 10+ Companies
          </div>
          <h1 className="hero-title animate-fade-in delay-100">
            Land Your Dream Job with
            <br />
            <span className="text-gradient">AI-Powered Prep</span>
          </h1>
          <p className="hero-sub animate-fade-in delay-200">
            CareerBoost AI analyzes your resume against your target company, identifies skill gaps,
            generates interview questions, and builds a week-wise roadmap — all in seconds.
          </p>
          <div className="hero-actions animate-fade-in delay-300">
            <button id="cta-start" className="btn btn-primary btn-lg" onClick={handleStart}>
              Start Free Analysis →
            </button>
            <a href="#features" className="btn btn-outline btn-lg">
              See Features
            </a>
          </div>

          {/* Company logos strip */}
          <div className="company-strip animate-fade-in delay-400">
            <span className="strip-label">Supports</span>
            <div className="strip-logos">
              {companies.map((c) => (
                <span key={c} className="strip-logo">{c}</span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ── Stats ─────────────────────────────────────────────── */}
      <section className="stats-section section-sm">
        <div className="container">
          <div className="stats-grid">
            {stats.map((s, i) => (
              <div key={s.label} className={`stat-card glass-card animate-fade-in delay-${(i + 1) * 100}`}>
                <div className="stat-value">{s.value}</div>
                <div className="stat-label">{s.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Features ──────────────────────────────────────────── */}
      <section id="features" className="features-section section">
        <div className="container">
          <div className="section-header">
            <div className="section-tag">What You Get</div>
            <h2 className="section-title">
              Everything You Need to <span className="text-gradient">Get Placed</span>
            </h2>
            <p className="section-sub">
              One intelligent system replaces hundreds of scattered resources.
            </p>
          </div>
          <div className="features-grid">
            {features.map((f, i) => (
              <div key={f.title} className={`feature-card glass-card animate-fade-in delay-${(i % 3 + 1) * 100}`}>
                <div className="feature-icon">{f.icon}</div>
                <h3 className="feature-title">{f.title}</h3>
                <p className="feature-desc">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── How It Works ──────────────────────────────────────── */}
      <section className="how-section section">
        <div className="container">
          <div className="section-header">
            <div className="section-tag">Student Journey</div>
            <h2 className="section-title">
              From Resume to <span className="text-gradient">Placement Ready</span>
            </h2>
          </div>
          <div className="steps-row">
            {[
              { step: '01', title: 'Upload Resume', desc: 'Drop your PDF resume. We parse and extract all content instantly.' },
              { step: '02', title: 'Select Company', desc: 'Choose from 10+ top campus recruiters or type any company name.' },
              { step: '03', title: 'AI Analysis', desc: 'RAG + Gemini analyses your resume against company requirements.' },
              { step: '04', title: 'Get Your Roadmap', desc: 'Receive score, skill gaps, Q&A, reviews, and a 6-week plan.' },
            ].map((s, i) => (
              <div key={s.step} className="how-step">
                <div className="how-step-num">{s.step}</div>
                <h3 className="how-step-title">{s.title}</h3>
                <p className="how-step-desc">{s.desc}</p>
                {i < 3 && <div className="how-connector" />}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA Banner ────────────────────────────────────────── */}
      <section className="cta-section section">
        <div className="container">
          <div className="cta-banner glass-card">
            <div className="cta-glow" />
            <h2 className="cta-title">Ready to boost your placement prep?</h2>
            <p className="cta-sub">Upload your resume and get your personalized analysis in under 60 seconds.</p>
            <button id="cta-bottom" className="btn btn-primary btn-lg" onClick={handleStart}>
              Get Started — It's Free →
            </button>
          </div>
        </div>
      </section>

      {/* ── Footer ────────────────────────────────────────────── */}
      <footer className="landing-footer">
        <div className="container">
          <span>⚡ CareerBoost AI</span>
          <span>Built for B.Tech students · Powered by Gemini AI + RAG</span>
        </div>
      </footer>
    </div>
  );
}
