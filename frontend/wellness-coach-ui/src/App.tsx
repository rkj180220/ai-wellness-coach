import React, { useState, useEffect } from 'react';
import './App.css';
import { HeartIcon, RobotIcon } from './components/Icons';
import InputPanel from './components/InputPanel';
import ResultsDisplay from './components/ResultsDisplay';
import FeedbackPanel from './components/FeedbackPanel';
import { analyzeText, analyzeAudio, AnalysisResult, healthCheck } from './services/api';

function App() {
  const [results, setResults] = useState<AnalysisResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isBackendOnline, setIsBackendOnline] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);

  useEffect(() => {
    // Check backend health on mount
    healthCheck()
      .then(() => setIsBackendOnline(true))
      .catch(() => setIsBackendOnline(false));
  }, []);

  const handleAnalyze = async (data: { text?: string; audio?: File }) => {
    setIsLoading(true);
    setError(null);
    setResults(null);
    setShowFeedback(false);

    try {
      let analysisResult: AnalysisResult;

      if (data.text) {
        analysisResult = await analyzeText(data.text);
      } else if (data.audio) {
        analysisResult = await analyzeAudio(data.audio);
      } else {
        throw new Error('No input provided');
      }

      setResults(analysisResult);
      setShowFeedback(true);
    } catch (err: any) {
      console.error('Analysis error:', err);
      setError(
        err.response?.data?.detail ||
        err.message ||
        'Failed to analyze. Please check if the backend is running.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewAnalysis = () => {
    setResults(null);
    setShowFeedback(false);
    setError(null);
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo">
            <HeartIcon />
            AI Wellness Coach
          </div>
          <div className="status-indicator" style={{ background: isBackendOnline ? 'var(--success-color)' : 'var(--danger-color)' }}>
            <div className="status-dot" />
            {isBackendOnline ? 'Backend Online' : 'Backend Offline'}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        {/* Hero Section */}
        {!results && (
          <div style={{ textAlign: 'center', padding: '3rem 0 2rem' }}>
            <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>
              <RobotIcon />
            </div>
            <h1 style={{
              fontSize: '2.5rem',
              fontWeight: 700,
              marginBottom: '1rem',
              background: 'linear-gradient(135deg, var(--primary-color), var(--secondary-color))',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text',
            }}>
              Welcome to Your Personal Wellness Coach
            </h1>
            <p style={{
              fontSize: '1.25rem',
              color: 'var(--text-secondary)',
              maxWidth: '700px',
              margin: '0 auto 2rem',
              lineHeight: '1.8',
            }}>
              Share how you're feeling today through text or voice, and receive personalized insights,
              wellness scores, and actionable advice powered by AI.
            </p>

            {!isBackendOnline && (
              <div className="alert alert-error" style={{ maxWidth: '600px', margin: '0 auto 2rem' }}>
                <strong>⚠️ Backend Not Connected</strong>
                <p style={{ marginTop: '0.5rem' }}>
                  Make sure the backend API is running at <code>http://localhost:8000</code>
                </p>
                <p style={{ marginTop: '0.5rem', fontSize: '0.875rem' }}>
                  Run: <code>python -m uvicorn src.api.main:app --reload</code>
                </p>
              </div>
            )}
          </div>
        )}

        {/* Input Panel */}
        {!results && (
          <InputPanel onAnalyze={handleAnalyze} isLoading={isLoading} />
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="card">
            <div className="loading">
              <div className="spinner" />
              <p style={{ fontSize: '1.125rem', color: 'var(--text-secondary)' }}>
                Analyzing your wellness check-in...
              </p>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-light)' }}>
                This may take a few moments
              </p>
            </div>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="card">
            <div className="alert alert-error">
              <strong>Error:</strong> {error}
            </div>
            <div style={{ textAlign: 'center', marginTop: '1rem' }}>
              <button className="btn btn-primary" onClick={handleNewAnalysis}>
                Try Again
              </button>
            </div>
          </div>
        )}

        {/* Results */}
        {results && (
          <>
            <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
              <button className="btn btn-secondary" onClick={handleNewAnalysis}>
                Start New Analysis
              </button>
            </div>

            <ResultsDisplay results={results} />

            {showFeedback && (
              <FeedbackPanel
                sessionId={results.session_id}
                onSubmitted={() => console.log('Feedback submitted')}
              />
            )}
          </>
        )}

        {/* Features Section */}
        {!results && (
          <div style={{ marginTop: '3rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
            <div className="card">
              <div style={{ fontSize: '2.5rem', marginBottom: '1rem', textAlign: 'center' }}>😊</div>
              <h3 style={{ marginBottom: '0.5rem', textAlign: 'center', color: 'var(--primary-color)' }}>
                Emotion Detection
              </h3>
              <p style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>
                AI-powered analysis of your emotional state with valence and arousal metrics
              </p>
            </div>

            <div className="card">
              <div style={{ fontSize: '2.5rem', marginBottom: '1rem', textAlign: 'center' }}>📊</div>
              <h3 style={{ marginBottom: '0.5rem', textAlign: 'center', color: 'var(--secondary-color)' }}>
                Wellness Scoring
              </h3>
              <p style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>
                Comprehensive 0-100 score based on sentiment, habits, and stress levels
              </p>
            </div>

            <div className="card">
              <div style={{ fontSize: '2.5rem', marginBottom: '1rem', textAlign: 'center' }}>💡</div>
              <h3 style={{ marginBottom: '0.5rem', textAlign: 'center', color: 'var(--accent-color)' }}>
                Personalized Advice
              </h3>
              <p style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>
                Actionable tips tailored to your specific situation and needs
              </p>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer style={{
        textAlign: 'center',
        padding: '2rem',
        color: 'var(--text-light)',
        fontSize: '0.875rem',
      }}>
        <p>
          AI Wellness Coach is a privacy-first tool running locally on your machine.
          <br />
          Your data never leaves your device. 🔒
        </p>
        <p style={{ marginTop: '0.5rem' }}>
          Powered by LangGraph, Ollama, Whisper & Langfuse
        </p>
      </footer>
    </div>
  );
}

export default App;

