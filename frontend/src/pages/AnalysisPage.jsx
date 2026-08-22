import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import './AnalysisPage.css';

const STEPS = [
  { icon: '📄', label: 'Parsing resume & extracting skills...', duration: 2000 },
  { icon: '🔍', label: 'Retrieving company data via RAG...', duration: 2500 },
  { icon: '🤖', label: 'Running AI analysis with Gemini...', duration: 3000 },
  { icon: '✅', label: 'Generating your personalized report...', duration: 1500 },
];

export default function AnalysisPage() {
  const navigate = useNavigate();
  const { analysisResults, selectedCompany } = useApp();
  const [currentStep, setCurrentStep] = useState(0);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    // Animate through steps
    let elapsed = 0;
    const totalDuration = STEPS.reduce((s, step) => s + step.duration, 0);
    const interval = setInterval(() => {
      elapsed += 50;
      setProgress(Math.min((elapsed / totalDuration) * 100, 95));

      let cumulative = 0;
      for (let i = 0; i < STEPS.length; i++) {
        cumulative += STEPS[i].duration;
        if (elapsed < cumulative) {
          setCurrentStep(i);
          break;
        }
      }
    }, 50);

    return () => clearInterval(interval);
  }, []);

  // Navigate when real results arrive
  useEffect(() => {
    if (analysisResults) {
      setProgress(100);
      setTimeout(() => navigate('/results'), 500);
    }
  }, [analysisResults]);

  return (
    <div className="analysis-page page-wrapper">
      <div className="analysis-glow" />
      <div className="analysis-glow-2" />

      <div className="analysis-center">
        {/* Animated ring */}
        <div className="analysis-ring animate-glow-pulse">
          <svg viewBox="0 0 120 120" className="ring-svg">
            <circle cx="60" cy="60" r="54" className="ring-track" />
            <circle
              cx="60" cy="60" r="54"
              className="ring-fill"
              strokeDasharray="339"
              strokeDashoffset={339 - (339 * progress) / 100}
            />
          </svg>
          <div className="ring-content">
            <div className="ring-icon">{STEPS[currentStep]?.icon}</div>
            <div className="ring-pct">{Math.round(progress)}%</div>
          </div>
        </div>

        <h1 className="analysis-title animate-fade-in">
          Analyzing your profile
          {selectedCompany && (
            <span className="analysis-company"> for <span className="text-gradient">{selectedCompany.name}</span></span>
          )}
        </h1>

        <div className="steps-list">
          {STEPS.map((step, i) => (
            <div
              key={i}
              className={`analysis-step ${i < currentStep ? 'done' : ''} ${i === currentStep ? 'active' : ''}`}
            >
              <div className="step-status">
                {i < currentStep ? '✓' : i === currentStep ? <span className="dot-pulse" /> : '○'}
              </div>
              <span className="step-text">{step.label}</span>
            </div>
          ))}
        </div>

        <p className="analysis-note">
          ⚡ Powered by Google Gemini AI + RAG pipeline
        </p>
      </div>
    </div>
  );
}
