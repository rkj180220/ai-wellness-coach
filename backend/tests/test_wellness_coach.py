"""
Simple unit tests for the wellness coach backend.
"""
import pytest
import numpy as np
from unittest.mock import Mock, patch

# Import modules to test
from src.utils import save_audio_to_file, normalize_audio
from src.prompts.templates import get_prompt, get_system_message
from src.evaluation.metrics import (
    calculate_wer,
    evaluate_emotion_classification,
    evaluate_wellness_score,
)


class TestUtils:
    """Test utility functions."""

    def test_normalize_audio(self):
        """Test audio normalization."""
        audio = np.array([0.5, 1.0, -0.5, -1.0])
        normalized = normalize_audio(audio)

        assert np.abs(normalized).max() <= 1.0
        assert normalized.shape == audio.shape

    def test_normalize_audio_zero(self):
        """Test normalization with all zeros."""
        audio = np.zeros(100)
        normalized = normalize_audio(audio)

        assert np.all(normalized == 0)


class TestPrompts:
    """Test prompt templates."""

    def test_get_prompt_emotion(self):
        """Test emotion prompt generation."""
        prompt = get_prompt("emotion_v1", transcript="I feel great today!")

        assert "I feel great today!" in prompt
        assert "emotion" in prompt.lower()
        assert "valence" in prompt.lower()
        assert "arousal" in prompt.lower()

    def test_get_prompt_summary(self):
        """Test summary prompt generation."""
        prompt = get_prompt("summary_v1", transcript="I slept 8 hours and exercised.")

        assert "I slept 8 hours and exercised." in prompt
        assert "habits" in prompt.lower()

    def test_get_system_message(self):
        """Test system message retrieval."""
        msg = get_system_message("wellness")

        assert len(msg) > 0
        assert "wellness" in msg.lower() or "coach" in msg.lower()


class TestMetrics:
    """Test evaluation metrics."""

    def test_calculate_wer_perfect(self):
        """Test WER with identical strings."""
        reference = "hello world"
        hypothesis = "hello world"

        wer_score = calculate_wer(reference, hypothesis)
        assert wer_score == 0.0

    def test_calculate_wer_different(self):
        """Test WER with different strings."""
        reference = "hello world"
        hypothesis = "goodbye world"

        wer_score = calculate_wer(reference, hypothesis)
        assert wer_score > 0.0

    def test_evaluate_emotion_classification(self):
        """Test emotion classification metrics."""
        y_true = ["happy", "sad", "happy", "anxious"]
        y_pred = ["happy", "sad", "sad", "anxious"]

        metrics = evaluate_emotion_classification(y_true, y_pred)

        assert "accuracy" in metrics
        assert "precision" in metrics
        assert "recall" in metrics
        assert "f1_score" in metrics
        assert 0 <= metrics["accuracy"] <= 1

    def test_evaluate_wellness_score(self):
        """Test wellness score evaluation."""
        true_scores = [50, 60, 70, 80]
        pred_scores = [52, 58, 72, 78]

        metrics = evaluate_wellness_score(true_scores, pred_scores)

        assert "mae" in metrics
        assert "rmse" in metrics
        assert "correlation" in metrics
        assert metrics["mae"] >= 0


class TestNodes:
    """Test LangGraph nodes."""

    def test_wellness_score_calculation(self):
        """Test wellness score node logic."""
        from src.langgraph_def.nodes import wellness_score_node, WellnessState

        state: WellnessState = {
            "emotion": {
                "emotion": "happy",
                "valence": 0.8,
                "arousal": 0.6,
            },
            "habits": {
                "habits": [
                    {"category": "sleep", "description": "8 hours", "status": "positive"},
                    {"category": "exercise", "description": "30 min", "status": "positive"},
                ],
            },
            "errors": [],
            "latencies": {},
        }

        result = wellness_score_node(state)

        assert "wellness_score" in result
        assert "wellness_components" in result
        assert 0 <= result["wellness_score"] <= 100
        assert "sentiment_score" in result["wellness_components"]


class TestOllamaClient:
    """Test Ollama client."""

    @patch('requests.post')
    def test_generate_success(self, mock_post):
        """Test successful generation (non-streaming)."""
        from src.ollama.client import OllamaClient

        # Mock response object to support .json() access
        mock_response = Mock()
        mock_response.json.return_value = {"response": "Hello world", "done": True}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        client = OllamaClient()
        result = client.generate(model="llama3", prompt="Hi")

        assert "text" in result
        assert result["text"] == "Hello world"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
