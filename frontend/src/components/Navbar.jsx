import { Link, useLocation } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import './Navbar.css';

const steps = [
  { path: '/upload', label: 'Upload Resume', step: 1 },
  { path: '/companies', label: 'Select Company', step: 2 },
  { path: '/analyzing', label: 'Analyzing', step: 3 },
  { path: '/results', label: 'Results', step: 4 },
];

export default function Navbar() {
  const { pathname } = useLocation();
  const { reset } = useApp();
  const currentStep = steps.find((s) => s.path === pathname)?.step || 0;

  return (
    <nav className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="navbar-logo" onClick={reset}>
          <span className="logo-icon">⚡</span>
          <span className="logo-text">CareerBoost <span className="logo-ai">AI</span></span>
        </Link>

        {currentStep > 0 && (
          <div className="navbar-steps">
            {steps.map((s) => (
              <div
                key={s.step}
                className={`nav-step ${s.step < currentStep ? 'done' : ''} ${s.step === currentStep ? 'active' : ''}`}
              >
                <div className="step-dot">
                  {s.step < currentStep ? '✓' : s.step}
                </div>
                <span className="step-label">{s.label}</span>
                {s.step < steps.length && <div className="step-connector" />}
              </div>
            ))}
          </div>
        )}

        <Link to="/" onClick={reset} className="btn btn-ghost btn-sm">
          ← New Analysis
        </Link>
      </div>
    </nav>
  );
}
