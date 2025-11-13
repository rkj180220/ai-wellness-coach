# AI Wellness Coach - Backend

Voice-first wellness coach powered by LangGraph, Ollama, Whisper, and Langfuse.

## 🏗️ Architecture

This backend implements a complete LangGraph-based workflow:

```
Audio Input → Whisper STT → LangGraph Orchestrator
                              ├─ Emotion Detection (Ollama)
                              ├─ Habit Summarization (Ollama)
                              ├─ Wellness Score Calculation
                              └─ Advice Generation (Ollama)
                              ↓
                           Langfuse Traces
                              ↓
                           REST API Response
```

## 📁 Project Structure

```
backend/
├── src/
│   ├── api/              # FastAPI REST endpoints
│   │   └── main.py       # API server with all endpoints
│   ├── langgraph/        # LangGraph workflow
│   │   ├── graph_def.py  # Graph definition & orchestration
│   │   └── nodes.py      # Node implementations
│   ├── ollama/           # Ollama LLM client
│   │   └── client.py     # HTTP client wrapper
│   ├── stt/              # Speech-to-Text
│   │   └── whisper_stt.py # Whisper integration
│   ├── langfuse/         # Observability
│   │   └── instrumentation.py # Tracing & logging
│   ├── prompts/          # Prompt templates
│   │   └── templates.py  # All wellness coach prompts
│   ├── evaluation/       # Metrics & evaluation
│   │   └── metrics.py    # WER, F1, latency, etc.
│   └── utils.py          # Utility functions
├── tests/                # Unit tests
│   └── test_wellness_coach.py
├── run_demo.py           # CLI demo script
├── requirements.txt      # Python dependencies
└── .env.example          # Environment configuration template
```

## 🚀 Quick Start

### 1. Prerequisites

- **Python 3.10+**
- **Ollama** installed and running ([https://ollama.com](https://ollama.com))
- **FFmpeg** (for audio processing)

### 2. Install Dependencies

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# .venv\Scripts\activate   # On Windows

# Install packages
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env with your settings
nano .env
```

Key variables:
- `OLLAMA_API_URL` - Ollama server URL (default: http://localhost:11434)
- `MODEL_ADVICE` - Model for advice generation (e.g., llama3)
- `MODEL_EMOTION` - Model for emotion detection
- `LANGFUSE_SECRET_KEY` - Langfuse secret key (optional, for observability)
- `LANGFUSE_PUBLIC_KEY` - Langfuse public key (optional, for observability)
- `LANGFUSE_BASE_URL` - Langfuse base URL (default: http://localhost:3000)

### 4. Pull Ollama Models

```bash
ollama pull llama3
# Optional: Pull specialized models
# ollama pull deepseek-r1
```

### 5. Run the Backend Server

```bash
# Start FastAPI server
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at:
- **Base URL**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/

### 6. Test with CLI Demo

```bash
# Analyze text directly
python run_demo.py --text "I slept 6 hours and feel anxious today."

# Record audio and analyze
python run_demo.py --record --duration 10

# Analyze existing audio file
python run_demo.py --audio sample.wav
```

## 🔌 API Endpoints

### Health Check
```http
GET /
```
Returns service status and availability of Ollama, Langfuse, Whisper.

### Analyze Audio
```http
POST /api/v1/analyze/audio
Content-Type: multipart/form-data

{
  "audio_file": <file>,
  "user_id": "optional",
  "session_id": "optional"
}
```
Returns complete wellness analysis including emotion, habits, score, advice.

### Analyze Text
```http
POST /api/v1/analyze/text
Content-Type: application/json

{
  "text": "I feel anxious and didn't sleep well",
  "user_id": "optional",
  "session_id": "optional"
}
```
Skip transcription, analyze text directly.

### Submit Feedback
```http
POST /api/v1/feedback
Content-Type: application/json

{
  "session_id": "abc-123",
  "empathy_rating": 5,
  "helpfulness_rating": 4,
  "actionability_rating": 5,
  "comments": "Great advice!"
}
```
Submit user feedback for evaluation.

### List Models
```http
GET /api/v1/models
```
Returns available Ollama models.

### Get Configuration
```http
GET /api/v1/config
```
Returns current configuration (non-sensitive).

## 🧪 Testing

Run unit tests:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

## 📊 Features Implemented

### ✅ Core Components
- [x] **LangGraph Workflow** - Complete graph-based orchestration
- [x] **Whisper STT** - Local speech-to-text (base model + faster-whisper)
- [x] **Ollama Integration** - Local LLM inference with streaming
- [x] **Langfuse Tracing** - Observability and performance tracking

### ✅ Wellness Features
- [x] **Emotion Detection** - Primary/secondary emotions, valence, arousal
- [x] **Habit Summarization** - Extract sleep, exercise, diet, mental health
- [x] **Wellness Score** - 0-100 score with transparent components
- [x] **Advice Generation** - Personalized, actionable tips with motivation

### ✅ API
- [x] **REST API** - FastAPI with complete endpoints
- [x] **Audio Upload** - Support for WAV, MP3, etc.
- [x] **Text Analysis** - Direct text input option
- [x] **Feedback Collection** - User ratings for evaluation

### ✅ Evaluation
- [x] **WER Calculation** - Word Error Rate for transcription
- [x] **Emotion Metrics** - Precision, Recall, F1 for classification
- [x] **Latency Tracking** - Per-component and total latency
- [x] **Consistency Testing** - Paraphrase evaluation support

### ✅ Quality
- [x] **Error Handling** - Graceful degradation
- [x] **Unit Tests** - Core functionality tested
- [x] **Documentation** - Comprehensive docstrings
- [x] **Configuration** - Environment-based config

## 🔧 Configuration Options

### Ollama Models
```bash
# Use different models for different tasks
MODEL_ADVICE=llama3          # General advice
MODEL_EMOTION=llama3         # Emotion detection
MODEL_SUMMARIZER=llama3      # Habit extraction
```

### Whisper Settings
```bash
WHISPER_MODEL=base          # tiny, base, small, medium, large
WHISPER_DEVICE=cpu          # cpu or cuda
```

### Recording Settings
```bash
RECORDING_DURATION=10       # Default recording seconds
RECORDING_SAMPLERATE=16000  # Sample rate (Hz)
```

## 📈 Wellness Score Formula

The wellness score (0-100) is calculated from:

```python
score = sentiment_score (0-30)     # Based on valence
      + valence_score (0-25)       # Emotional positivity
      + habit_score (0-25)         # Positive vs negative habits
      + stress_score (0-20)        # Inverse of stress level
```

All components are transparent and returned in the API response.

## 🔒 Privacy & Security

- **Local Processing** - All LLM inference runs locally via Ollama
- **No PHI Leakage** - Transcripts stay local by default
- **Langfuse Optional** - Can run without external observability
- **CORS Configured** - Update for production use

## 🐛 Troubleshooting

### Ollama Connection Failed
```bash
# Check if Ollama is running
ollama list

# Start Ollama daemon
ollama serve
```

### Import Errors
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt

# Check Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Slow Transcription
```bash
# Use faster-whisper instead
# Edit src/stt/whisper_stt.py or set flag in code
```

### Model Not Found
```bash
# Pull required model
ollama pull llama3
```

## 📚 Example Response

```json
{
  "session_id": "abc-123",
  "transcript": "I slept only 5 hours and feel anxious",
  "emotion": {
    "emotion": "anxious",
    "secondary": ["tired"],
    "valence": -0.4,
    "arousal": 0.6,
    "confidence": 0.85
  },
  "habits": {
    "habits": [
      {"category": "sleep", "description": "5 hours", "status": "negative"}
    ],
    "concerns": ["insufficient sleep", "anxiety"],
    "strengths": [],
    "summary": "Low sleep and elevated anxiety noted."
  },
  "wellness_score": 42,
  "wellness_components": {
    "sentiment_score": 9.0,
    "valence_score": 7.5,
    "habit_score": 8.3,
    "stress_score": 8.0
  },
  "advice": {
    "tips": [
      {
        "category": "sleep",
        "action": "Try to get 7-8 hours tonight",
        "why": "Improves mood and reduces anxiety"
      }
    ],
    "motivation": "Small steps lead to big changes.",
    "disclaimer": "",
    "resources": []
  },
  "latencies": {
    "transcription": 1200,
    "emotion_detection": 800,
    "habit_summarization": 900,
    "wellness_score": 5,
    "advice_generation": 1500
  },
  "errors": []
}
```

## 🚢 Deployment

### Docker (Coming Soon)
```bash
docker-compose up
```

### Production Considerations
- Use `gunicorn` or `uvicorn` workers
- Configure CORS properly
- Enable HTTPS
- Set up logging/monitoring
- Use production-grade database for session storage

## 📖 Next Steps

- [ ] Add database for user history
- [ ] Implement RAG for health knowledge base
- [ ] Add multi-language support
- [ ] Create Docker deployment
- [ ] Build frontend UI

## 📄 License

MIT License - See LICENSE file

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

---

**Made with ❤️ for wellness and AI**

