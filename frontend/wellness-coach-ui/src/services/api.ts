import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface EmotionData {
  emotion: string;
  secondary?: string[];
  valence: number;
  arousal: number;
  confidence?: number;
}

export interface Habit {
  category: string;
  description: string;
  status: 'positive' | 'negative' | 'neutral';
}

export interface HabitsData {
  habits: Habit[];
  concerns?: string[];
  strengths?: string[];
  summary: string;
}

export interface Tip {
  category: string;
  action: string;
  why?: string;
}

export interface AdviceData {
  tips: Tip[];
  motivation: string;
  disclaimer?: string;
  resources?: string[];
}

export interface WellnessComponents {
  sentiment_score: number;
  valence_score: number;
  habit_score: number;
  stress_score: number;
}

export interface AnalysisResult {
  session_id: string;
  transcript: string;
  emotion: EmotionData;
  habits: HabitsData;
  wellness_score: number;
  wellness_components: WellnessComponents;
  advice: AdviceData;
  latencies?: Record<string, number>;
  errors?: string[];
}

export interface FeedbackData {
  session_id: string;
  empathy_rating: number;
  helpfulness_rating: number;
  actionability_rating: number;
  comments?: string;
}

// API Functions
export const healthCheck = async () => {
  const response = await api.get('/');
  return response.data;
};

export const analyzeText = async (text: string, userId?: string): Promise<AnalysisResult> => {
  const response = await api.post('/api/v1/analyze/text', {
    text,
    user_id: userId || 'anonymous',
  });
  return response.data;
};

export const analyzeAudio = async (audioFile: File, userId?: string): Promise<AnalysisResult> => {
  const formData = new FormData();
  formData.append('audio_file', audioFile);
  if (userId) {
    formData.append('user_id', userId);
  }

  const response = await api.post('/api/v1/analyze/audio', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const submitFeedback = async (feedback: FeedbackData) => {
  const response = await api.post('/api/v1/feedback', feedback);
  return response.data;
};

export const getModels = async () => {
  const response = await api.get('/api/v1/models');
  return response.data;
};

export const getConfig = async () => {
  const response = await api.get('/api/v1/config');
  return response.data;
};

export default api;

