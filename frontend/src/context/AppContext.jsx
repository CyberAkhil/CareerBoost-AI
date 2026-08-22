import { createContext, useContext, useState } from 'react';

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [sessionId, setSessionId] = useState('');
  const [atsScore, setAtsScore] = useState(null);
  const [atsFeedback, setAtsFeedback] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState(null);
  const [analysisResults, setAnalysisResults] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const reset = () => {
    setResumeFile(null);
    setResumeText('');
    setSessionId('');
    setAtsScore(null);
    setAtsFeedback([]);
    setSelectedCompany(null);
    setAnalysisResults(null);
    setIsAnalyzing(false);
  };

  return (
    <AppContext.Provider
      value={{
        resumeFile, setResumeFile,
        resumeText, setResumeText,
        sessionId, setSessionId,
        atsScore, setAtsScore,
        atsFeedback, setAtsFeedback,
        selectedCompany, setSelectedCompany,
        analysisResults, setAnalysisResults,
        isAnalyzing, setIsAnalyzing,
        reset,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}
