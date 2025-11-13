import React from 'react';
import { SmileIcon, HeartIcon, TrophyIcon, LightbulbIcon, ClockIcon, WarningIcon } from './Icons';
import { AnalysisResult } from '../services/api';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
} from 'recharts';

interface ResultsDisplayProps {
  results: AnalysisResult;
}

const ResultsDisplay: React.FC<ResultsDisplayProps> = ({ results }) => {
  const getScoreColor = (score: number) => {
    if (score >= 70) return 'var(--success-color)';
    if (score >= 50) return 'var(--warning-color)';
    return 'var(--danger-color)';
  };

  const getEmotionEmoji = (emotion: string) => {
    const emojiMap: Record<string, string> = {
      happy: '😊',
      sad: '😢',
      anxious: '😰',
      angry: '😠',
      calm: '😌',
      excited: '🤩',
      tired: '😴',
      stressed: '😫',
    };
    return emojiMap[emotion.toLowerCase()] || '😐';
  };

  const getStatusIcon = (status: string) => {
    if (status === 'positive') return '✅';
    if (status === 'negative') return '❌';
    return '➖';
  };

  // Check if we have valid data for each section
  const hasEmotion = results.emotion && typeof results.emotion === 'object' && Object.keys(results.emotion).length > 0 && results.emotion.emotion;
  const hasHabits = results.habits && typeof results.habits === 'object' && Object.keys(results.habits).length > 0 && results.habits.habits;
  const hasAdvice = results.advice && typeof results.advice === 'object' && Object.keys(results.advice).length > 0 && results.advice.tips;
  const hasComponents = results.wellness_components && typeof results.wellness_components === 'object' && Object.keys(results.wellness_components).length > 0;

  // Prepare data for radar chart only if we have components
  const radarData = hasComponents ? [
    {
      category: 'Sentiment',
      value: (results.wellness_components.sentiment_score / 30) * 100,
      fullMark: 100,
    },
    {
      category: 'Valence',
      value: (results.wellness_components.valence_score / 25) * 100,
      fullMark: 100,
    },
    {
      category: 'Habits',
      value: (results.wellness_components.habit_score / 25) * 100,
      fullMark: 100,
    },
    {
      category: 'Stress',
      value: (results.wellness_components.stress_score / 20) * 100,
      fullMark: 100,
    },
  ] : [];

  // Prepare data for bar chart only if we have components
  const barData = hasComponents ? [
    {
      name: 'Sentiment',
      score: results.wellness_components.sentiment_score,
      max: 30,
    },
    {
      name: 'Valence',
      score: results.wellness_components.valence_score,
      max: 25,
    },
    {
      name: 'Habits',
      score: results.wellness_components.habit_score,
      max: 25,
    },
    {
      name: 'Stress',
      score: results.wellness_components.stress_score,
      max: 20,
    },
  ] : [];

  const barColors = ['#9B87C7', '#87C7B7', '#A8D5BA', '#FFD89B'];

  return (
    <div style={{ marginTop: '2rem' }}>
      {/* Errors - Show first if any */}
      {results.errors && results.errors.length > 0 && (
        <div className="card">
          <div className="alert alert-error">
            <WarningIcon />
            <div>
              <strong>Analysis encountered some issues:</strong>
              <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
                {results.errors.map((error, idx) => (
                  <li key={idx}>{error}</li>
                ))}
              </ul>
              <p style={{ marginTop: '1rem', fontSize: '0.875rem' }}>
                Some features may not be available. The wellness score shown is a partial result.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Transcript */}
      {results.transcript && (
        <div className="card">
          <div className="card-header">
            <HeartIcon />
            <h2 className="card-title">Your Check-in</h2>
          </div>
          <p style={{ fontSize: '1.125rem', lineHeight: '1.8', color: 'var(--text-primary)' }}>
            "{results.transcript}"
          </p>
        </div>
      )}

      {/* Wellness Score */}
      <div className="card">
        <div className="score-display">
          <div className="score-value" style={{ color: getScoreColor(results.wellness_score) }}>
            {results.wellness_score}
            <span style={{ fontSize: '2rem', opacity: 0.7 }}>/100</span>
          </div>
          <div className="score-label">Wellness Score</div>
          <div style={{ marginTop: '1rem' }}>
            <div className="progress-bar" style={{ height: '12px' }}>
              <div
                className="progress-fill"
                style={{
                  width: `${results.wellness_score}%`,
                  background: getScoreColor(results.wellness_score),
                }}
              />
            </div>
          </div>
        </div>

        {/* Score Breakdown - Bar Chart */}
        <div style={{ marginTop: '2rem' }}>
          <h3 style={{ marginBottom: '1rem', textAlign: 'center', color: 'var(--text-primary)' }}>
            Score Components
          </h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis dataKey="name" stroke="var(--text-secondary)" />
              <YAxis stroke="var(--text-secondary)" />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-card)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="score" radius={[8, 8, 0, 0]}>
                {barData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={barColors[index]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Radar Chart */}
        <div style={{ marginTop: '2rem' }}>
          <h3 style={{ marginBottom: '1rem', textAlign: 'center', color: 'var(--text-primary)' }}>
            Wellness Profile
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="var(--border-color)" />
              <PolarAngleAxis dataKey="category" stroke="var(--text-secondary)" />
              <PolarRadiusAxis angle={90} domain={[0, 100]} stroke="var(--text-light)" />
              <Radar
                name="Score"
                dataKey="value"
                stroke="var(--primary-color)"
                fill="var(--primary-color)"
                fillOpacity={0.6}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Emotion */}
      {hasEmotion ? (
      <div className="card">
        <div className="card-header">
          <SmileIcon />
          <h2 className="card-title">Emotional State</h2>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
          <span style={{ fontSize: '3rem' }}>
            {getEmotionEmoji(results.emotion?.emotion)}
          </span>
          <div style={{ flex: 1 }}>
            <h3 style={{ fontSize: '1.5rem', marginBottom: '0.5rem', color: 'var(--primary-color)' }}>
              {results.emotion?.emotion ? results.emotion.emotion.charAt(0).toUpperCase() + results.emotion.emotion.slice(1) : 'Unknown'}
            </h3>
            {results.emotion?.secondary && results.emotion.secondary.length > 0 && (
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                {results.emotion.secondary.map((sec, idx) => (
                  <span key={idx} className="badge">
                    {sec}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
              Valence
            </div>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{
                  width: `${(((results.emotion?.valence ?? 0) + 1) / 2) * 100}%`,
                  background: (results.emotion?.valence ?? 0) > 0 ? 'var(--success-color)' : 'var(--danger-color)',
                }}
              />
            </div>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
              {(results.emotion?.valence ?? 0) > 0 ? 'Positive' : 'Negative'} ({(results.emotion?.valence ?? 0).toFixed(2)})
            </div>
          </div>

          <div>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
              Arousal
            </div>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{
                  width: `${(results.emotion?.arousal ?? 0) * 100}%`,
                  background: 'var(--secondary-color)',
                }}
              />
            </div>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
              {(results.emotion?.arousal ?? 0) > 0.5 ? 'High' : 'Low'} Energy ({(results.emotion?.arousal ?? 0).toFixed(2)})
            </div>
          </div>

          {results.emotion?.confidence !== undefined && (
            <div>
              <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                Confidence
              </div>
              <div className="progress-bar">
                <div
                  className="progress-fill"
                  style={{
                    width: `${(results.emotion?.confidence ?? 0) * 100}%`,
                    background: 'var(--primary-color)',
                  }}
                />
              </div>
              <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                {((results.emotion?.confidence ?? 0) * 100).toFixed(0)}%
              </div>
            </div>
          )}
        </div>
      </div>
      ) : null}

      {hasHabits ? (
      <div className="card">
        <div className="card-header">
          <TrophyIcon />
          <h2 className="card-title">Habits & Lifestyle</h2>
        </div>

        {results.habits.summary && (
          <div className="alert alert-info" style={{ marginBottom: '1.5rem' }}>
            <strong>Summary:</strong> {results.habits.summary}
          </div>
        )}

        <div style={{ display: 'grid', gap: '1rem', marginBottom: '1.5rem' }}>
          {results.habits.habits.map((habit, idx) => (
            <div
              key={idx}
              style={{
                padding: '1rem',
                background: 'var(--bg-secondary)',
                borderRadius: 'var(--border-radius-sm)',
                display: 'flex',
                alignItems: 'center',
                gap: '1rem',
              }}
            >
              <span style={{ fontSize: '1.5rem' }}>{getStatusIcon(habit.status)}</span>
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                  {habit.category}
                </div>
                <div style={{ color: 'var(--text-secondary)' }}>{habit.description}</div>
              </div>
              <span className={`badge badge-${habit.status === 'positive' ? 'success' : habit.status === 'negative' ? 'danger' : ''}`}>
                {habit.status}
              </span>
            </div>
          ))}
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
          {results.habits.strengths && results.habits.strengths.length > 0 && (
            <div style={{ padding: '1rem', background: 'rgba(168, 213, 186, 0.1)', borderRadius: 'var(--border-radius-sm)' }}>
              <div style={{ fontWeight: 600, color: 'var(--success-color)', marginBottom: '0.5rem' }}>
                💪 Strengths
              </div>
              <ul style={{ margin: 0, paddingLeft: '1.5rem', color: 'var(--text-secondary)' }}>
                {results.habits.strengths.map((strength, idx) => (
                  <li key={idx}>{strength}</li>
                ))}
              </ul>
            </div>
          )}

          {results.habits.concerns && results.habits.concerns.length > 0 && (
            <div style={{ padding: '1rem', background: 'rgba(255, 216, 155, 0.1)', borderRadius: 'var(--border-radius-sm)' }}>
              <div style={{ fontWeight: 600, color: '#8B6914', marginBottom: '0.5rem' }}>
                ⚠️ Areas for Improvement
              </div>
              <ul style={{ margin: 0, paddingLeft: '1.5rem', color: 'var(--text-secondary)' }}>
                {results.habits.concerns.map((concern, idx) => (
                  <li key={idx}>{concern}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
      ) : null}

      {hasAdvice ? (
      <div className="card">
        <div className="card-header">
          <LightbulbIcon />
          <h2 className="card-title">Personalized Advice</h2>
        </div>

        {results.advice.motivation && (
          <div className="alert alert-success" style={{ marginBottom: '1.5rem', fontSize: '1.125rem' }}>
            <strong>🌟 {results.advice.motivation}</strong>
          </div>
        )}

        <div style={{ display: 'grid', gap: '1rem', marginBottom: '1.5rem' }}>
          {results.advice.tips?.map((tip, idx) => (
            <div
              key={idx}
              style={{
                padding: '1.5rem',
                background: 'var(--bg-secondary)',
                borderRadius: 'var(--border-radius)',
                borderLeft: '4px solid var(--primary-color)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem' }}>
                <div
                  style={{
                    width: '32px',
                    height: '32px',
                    background: 'var(--primary-color)',
                    color: 'white',
                    borderRadius: '50%',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 'bold',
                    flexShrink: 0,
                  }}
                >
                  {idx + 1}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                    <span className="badge">{tip.category}</span>
                  </div>
                  <div style={{ fontSize: '1.125rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
                    {tip.action}
                  </div>
                  {tip.why && (
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
                      <strong>Why:</strong> {tip.why}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>

        {results.advice.disclaimer && (
          <div className="alert alert-error">
            <WarningIcon />
            <div>
              <strong>Important Note:</strong> {results.advice.disclaimer}
            </div>
          </div>
        )}

        {results.advice.resources && results.advice.resources.length > 0 && (
          <div style={{ marginTop: '1rem' }}>
            <strong style={{ color: 'var(--text-primary)' }}>📚 Recommended Resources:</strong>
            <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem', color: 'var(--text-secondary)' }}>
              {results.advice.resources.map((resource, idx) => (
                <li key={idx}>{resource}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
      ) : null}

      {/* Performance */}
      {results.latencies && Object.keys(results.latencies).length > 0 && (
        <div className="card">
          <div className="card-header">
            <ClockIcon />
            <h2 className="card-title">Analysis Performance</h2>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
            {Object.entries(results.latencies).map(([component, latency]) => (
              <div key={component} style={{ textAlign: 'center', padding: '1rem', background: 'var(--bg-secondary)', borderRadius: 'var(--border-radius-sm)' }}>
                <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--primary-color)' }}>
                  {latency.toFixed(0)}ms
                </div>
                <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', textTransform: 'capitalize' }}>
                  {component.replace('_', ' ')}
                </div>
              </div>
            ))}
            <div style={{ textAlign: 'center', padding: '1rem', background: 'var(--primary-light)', borderRadius: 'var(--border-radius-sm)' }}>
              <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--primary-dark)' }}>
                {Object.values(results.latencies).reduce((a, b) => a + b, 0).toFixed(0)}ms
              </div>
              <div style={{ fontSize: '0.875rem', color: 'var(--primary-dark)', fontWeight: 600 }}>
                Total Time
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResultsDisplay;

