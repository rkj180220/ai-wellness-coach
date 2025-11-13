"""
API integration tests for wellness coach endpoints.
"""
import pytest
from fastapi.testclient import TestClient
import json
import io

from src.api.main import app

client = TestClient(app)


class TestHealthEndpoints:
    """Test health check and status endpoints."""

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "services" in data

    def test_get_config(self):
        """Test configuration endpoint."""
        response = client.get("/api/v1/config")
        assert response.status_code == 200

        data = response.json()
        assert "ollama_url" in data
        assert "models" in data
        assert "whisper" in data


class TestAnalysisEndpoints:
    """Test analysis endpoints."""

    def test_analyze_text_simple(self):
        """Test text analysis with simple input."""
        payload = {
            "text": "I feel happy and slept well",
            "user_id": "test_user"
        }

        response = client.post("/api/v1/analyze/text", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "transcript" in data
        assert data["transcript"] == payload["text"]
        assert "emotion" in data
        assert "habits" in data
        assert "wellness_score" in data
        assert "advice" in data

    def test_analyze_text_anxious(self):
        """Test text analysis with anxious content."""
        payload = {
            "text": "I only slept 4 hours and feel very anxious about work",
        }

        response = client.post("/api/v1/analyze/text", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "wellness_score" in data
        # Score should be lower for negative content
        assert data["wellness_score"] < 60

    def test_analyze_text_missing_text(self):
        """Test text analysis with missing text field."""
        payload = {}

        response = client.post("/api/v1/analyze/text", json=payload)
        assert response.status_code == 422  # Validation error


class TestFeedbackEndpoints:
    """Test feedback submission."""

    def test_submit_feedback_valid(self):
        """Test submitting valid feedback."""
        payload = {
            "session_id": "test-session-123",
            "empathy_rating": 5,
            "helpfulness_rating": 4,
            "actionability_rating": 5,
            "comments": "Great advice!"
        }

        response = client.post("/api/v1/feedback", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "success"
        assert data["session_id"] == payload["session_id"]

    def test_submit_feedback_invalid_rating(self):
        """Test submitting feedback with invalid rating."""
        payload = {
            "session_id": "test-session-123",
            "empathy_rating": 10,  # Invalid: should be 1-5
            "helpfulness_rating": 4,
            "actionability_rating": 5,
        }

        response = client.post("/api/v1/feedback", json=payload)
        assert response.status_code == 422  # Validation error


class TestModelEndpoints:
    """Test model management endpoints."""

    def test_list_models(self):
        """Test listing available models."""
        response = client.get("/api/v1/models")

        # This might fail if Ollama is not running
        if response.status_code == 200:
            data = response.json()
            assert "models" in data
            assert isinstance(data["models"], list)


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

