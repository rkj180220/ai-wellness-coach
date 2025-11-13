import React, { useState } from 'react';
import { StarIcon, PaperPlaneIcon } from './Icons';
import { submitFeedback, FeedbackData } from '../services/api';

interface FeedbackPanelProps {
  sessionId: string;
  onSubmitted?: () => void;
}

const FeedbackPanel: React.FC<FeedbackPanelProps> = ({ sessionId, onSubmitted }) => {
  const [empathyRating, setEmpathyRating] = useState(0);
  const [helpfulnessRating, setHelpfulnessRating] = useState(0);
  const [actionabilityRating, setActionabilityRating] = useState(0);
  const [comments, setComments] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);

  const handleSubmit = async () => {
    if (empathyRating === 0 || helpfulnessRating === 0 || actionabilityRating === 0) {
      alert('Please provide ratings for all categories');
      return;
    }

    setIsSubmitting(true);

    const feedbackData: FeedbackData = {
      session_id: sessionId,
      empathy_rating: empathyRating,
      helpfulness_rating: helpfulnessRating,
      actionability_rating: actionabilityRating,
      comments: comments.trim() || undefined,
    };

    try {
      await submitFeedback(feedbackData);
      setIsSubmitted(true);
      onSubmitted?.();
    } catch (error) {
      console.error('Error submitting feedback:', error);
      alert('Failed to submit feedback. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const RatingStars = ({ rating, setRating, label }: { rating: number; setRating: (r: number) => void; label: string }) => (
    <div style={{ marginBottom: '1.5rem' }}>
      <div style={{ marginBottom: '0.5rem', fontWeight: 500, color: 'var(--text-primary)' }}>
        {label}
      </div>
      <div style={{ display: 'flex', gap: '0.5rem' }}>
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            onClick={() => setRating(star)}
            style={{
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              padding: 0,
              fontSize: '2rem',
              color: star <= rating ? 'var(--warning-color)' : 'var(--border-color)',
              transition: 'all 0.2s ease',
            }}
            onMouseEnter={(e) => {
              if (star > rating) {
                e.currentTarget.style.color = 'var(--warning-color)';
                e.currentTarget.style.opacity = '0.5';
              }
            }}
            onMouseLeave={(e) => {
              if (star > rating) {
                e.currentTarget.style.color = 'var(--border-color)';
                e.currentTarget.style.opacity = '1';
              }
            }}
          >
            <StarIcon />
          </button>
        ))}
        <span style={{ marginLeft: '1rem', alignSelf: 'center', color: 'var(--text-secondary)' }}>
          {rating > 0 ? `${rating}/5` : 'Not rated'}
        </span>
      </div>
    </div>
  );

  if (isSubmitted) {
    return (
      <div className="card">
        <div className="alert alert-success" style={{ textAlign: 'center', padding: '2rem' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>✓</div>
          <h3 style={{ marginBottom: '0.5rem' }}>Thank You for Your Feedback!</h3>
          <p style={{ color: 'var(--text-secondary)' }}>
            Your input helps us improve the AI Wellness Coach experience.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <StarIcon />
        <h2 className="card-title">Share Your Feedback</h2>
      </div>

      <p style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)' }}>
        Help us improve by rating your experience with the wellness analysis:
      </p>

      <RatingStars
        rating={empathyRating}
        setRating={setEmpathyRating}
        label="Empathy - Did the analysis understand your emotional state?"
      />

      <RatingStars
        rating={helpfulnessRating}
        setRating={setHelpfulnessRating}
        label="Helpfulness - Was the advice useful and relevant?"
      />

      <RatingStars
        rating={actionabilityRating}
        setRating={setActionabilityRating}
        label="Actionability - Can you easily act on the recommendations?"
      />

      <div className="form-group">
        <label className="form-label">Additional Comments (Optional)</label>
        <textarea
          className="form-textarea"
          placeholder="Share any additional thoughts or suggestions..."
          value={comments}
          onChange={(e) => setComments(e.target.value)}
          rows={4}
        />
      </div>

      <div style={{ textAlign: 'center', marginTop: '1.5rem' }}>
        <button
          className="btn btn-primary"
          onClick={handleSubmit}
          disabled={isSubmitting || empathyRating === 0 || helpfulnessRating === 0 || actionabilityRating === 0}
          style={{ fontSize: '1.125rem', padding: '1rem 2rem' }}
        >
          {isSubmitting ? (
            <>
              <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }} />
              Submitting...
            </>
          ) : (
            <>
              <PaperPlaneIcon />
              Submit Feedback
            </>
          )}
        </button>
      </div>
    </div>
  );
};

export default FeedbackPanel;

