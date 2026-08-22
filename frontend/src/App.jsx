import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import Navbar from './components/Navbar';
import LandingPage from './pages/LandingPage';
import UploadPage from './pages/UploadPage';
import CompanySelectPage from './pages/CompanySelectPage';
import AnalysisPage from './pages/AnalysisPage';
import ResultsPage from './pages/ResultsPage';
import './App.css';

function Layout({ children, showNav }) {
  return (
    <>
      {showNav && <Navbar />}
      <main>{children}</main>
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppProvider>
        <Routes>
          <Route path="/" element={
            <Layout showNav={false}><LandingPage /></Layout>
          } />
          <Route path="/upload" element={
            <Layout showNav><UploadPage /></Layout>
          } />
          <Route path="/companies" element={
            <Layout showNav><CompanySelectPage /></Layout>
          } />
          <Route path="/analyzing" element={
            <Layout showNav><AnalysisPage /></Layout>
          } />
          <Route path="/results" element={
            <Layout showNav><ResultsPage /></Layout>
          } />
        </Routes>
      </AppProvider>
    </BrowserRouter>
  );
}
