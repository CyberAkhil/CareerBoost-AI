import { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { uploadResume } from '../services/api';
import './UploadPage.css';

export default function UploadPage() {
  const navigate = useNavigate();
  const { setResumeFile, setResumeText, setSessionId, setAtsScore, setAtsFeedback } = useApp();
  const fileInputRef = useRef(null);

  const [isDragging, setIsDragging] = useState(false);
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [errorType, setErrorType] = useState(''); // 'not_resume' | 'technical' | ''
  const [uploadResult, setUploadResult] = useState(null);

  const handleFile = async (f) => {
    // ── Client-side checks ───────────────────────────────────────────────────
    if (!f) return;

    // Reject non-PDF files immediately with clear messaging
    if (f.type !== 'application/pdf' && !f.name.toLowerCase().endsWith('.pdf')) {
      setError(
        `"${f.name}" is not a PDF file. Please upload your resume as a PDF.\n` +
        'Tip: Export from Google Docs → File → Download → PDF Document'
      );
      setErrorType('not_resume');
      setFile(null);
      return;
    }

    if (f.size > 5 * 1024 * 1024) {
      setError('File size must be under 5MB. Try compressing or re-exporting your resume.');
      setErrorType('technical');
      return;
    }

    setError('');
    setErrorType('');
    setFile(f);
    setUploading(true);

    try {
      const result = await uploadResume(f);
      setUploadResult(result);
      setResumeFile(f);
      setResumeText(result.resume_text);
      setSessionId(result.session_id);
      setAtsScore(result.ats_score);
      setAtsFeedback(result.ats_feedback);
    } catch (err) {
      const detail = err.response?.data?.detail || '';
      // Detect if backend says this is not a resume
      const isNotResume = detail.toLowerCase().includes("doesn't appear") ||
        detail.toLowerCase().includes('not a resume') ||
        detail.toLowerCase().includes('looks like a') ||
        detail.toLowerCase().includes('too short');
      setError(detail || 'Upload failed. Make sure the backend server is running.');
      setErrorType(isNotResume ? 'not_resume' : 'technical');
      setFile(null);
      setUploadResult(null);
    } finally {
      setUploading(false);
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const f = e.dataTransfer.files[0];
    handleFile(f);
  };

  return (
    <div className="upload-page page-wrapper">
      <div className="upload-glow" />
      <div className="container">
        <div className="upload-header animate-fade-in">
          <div className="section-tag">Step 1 of 4</div>
          <h1 className="upload-title">Upload Your Resume</h1>
          <p className="upload-sub">
            Drop your PDF resume and we'll instantly parse it and run an ATS compatibility check.
          </p>
        </div>

        <div className="upload-content">
          {/* Drop Zone */}
          <div
            id="drop-zone"
            className={`drop-zone glass-card animate-scale-in ${isDragging ? 'dragging' : ''} ${file ? 'has-file' : ''}`}
            onDragEnter={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={onDrop}
            onClick={() => !uploading && fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              id="resume-file-input"
              accept=".pdf"
              style={{ display: 'none' }}
              onChange={(e) => handleFile(e.target.files[0])}
            />

            {uploading ? (
              <div className="upload-loading">
                <div className="upload-spinner" />
                <p className="upload-loading-text">Parsing your resume...</p>
                <p className="upload-loading-sub">Running ATS compatibility check...</p>
              </div>
            ) : file && uploadResult ? (
              <div className="upload-success">
                <div className="success-icon">✓</div>
                <p className="success-filename">{file.name}</p>
                <p className="success-size">{(file.size / 1024).toFixed(0)} KB · PDF</p>
                <button
                  className="btn btn-ghost btn-sm"
                  onClick={(e) => {
                    e.stopPropagation();
                    setFile(null);
                    setUploadResult(null);
                    setError('');
                  }}
                >
                  Change file
                </button>
              </div>
            ) : (
              <div className="upload-idle">
                <div className="upload-icon animate-float">📄</div>
                <p className="upload-prompt">
                  <strong>Drag & drop your resume</strong>
                </p>
                <p className="upload-prompt-sub">or click to browse · PDF only · Max 5MB</p>
              </div>
            )}
          </div>

          {error && (
            <div className="upload-error animate-fade-in">
              ⚠️ {error}
            </div>
          )}

          {/* ATS Results */}
          {uploadResult && (
            <div className="ats-panel glass-card animate-fade-in">
              <div className="ats-header">
                <h3 className="ats-title">⚡ ATS Pre-Check Results</h3>
                <div className={`ats-score-badge ${uploadResult.ats_score >= 70 ? 'good' : uploadResult.ats_score >= 50 ? 'ok' : 'bad'}`}>
                  {uploadResult.ats_score}% ATS Score
                </div>
              </div>

              <div className="ats-bar-wrap">
                <div className="progress-bar">
                  <div
                    className="progress-fill"
                    style={{ width: `${uploadResult.ats_score}%` }}
                  />
                </div>
              </div>

              <ul className="ats-feedback-list">
                {uploadResult.ats_feedback.map((fb, i) => (
                  <li key={i} className="ats-feedback-item">{fb}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Next button */}
          <div className="upload-actions animate-fade-in delay-200">
            <button
              id="btn-next-company"
              className="btn btn-primary btn-lg"
              disabled={!uploadResult}
              onClick={() => navigate('/companies')}
            >
              Select Target Company →
            </button>
            {!uploadResult && (
              <p className="upload-hint">Upload your resume to continue</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
