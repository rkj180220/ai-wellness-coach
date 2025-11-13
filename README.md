# AI Wellness Coach

> **Local, voice-first wellness coach** powered by LangGraph + Ollama + Whisper + Langfuse

A privacy-first AI wellness assistant that listens to your voice check-ins, analyzes your emotional state and habits, calculates a transparent wellness score, and provides personalized, empathetic advice—all running locally on your machine.

## 🌟 Key Features

- ✅ **100% Local Processing** - All LLM inference via Ollama, no data sent to external APIs
- ✅ **Voice-First Interface** - Record audio check-ins or upload audio files
- ✅ **Emotion Detection** - Analyzes emotions with valence and arousal scores
- ✅ **Habit Tracking** - Automatically extracts sleep, exercise, diet, and mental health patterns
- ✅ **Transparent Wellness Score** - 0-100 score with clear component breakdown
- ✅ **Personalized Advice** - Actionable tips based on your unique situation
- ✅ **Observability** - Complete tracing and metrics via Langfuse
- ✅ **REST API** - Clean API for frontend integration

## 🏗️ Architecture

```
┌─────────────────┐
│  Voice Input    │
│  (Audio File)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Whisper STT    │  ← Local transcription
│  (OpenAI/Faster)│
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│         LangGraph Orchestrator          │
│  ┌───────────────┐  ┌─────────────────┐ │
│  │   Emotion     │  │     Habit       │ │
│  │  Detection    │  │  Summarization  │ │ ← Parallel execution
│  │  (Ollama)     │  │    (Ollama)     │ │
│  └───────┬───────┘  └────────┬────────┘ │
│          │                   │          │
│          └─────────┬─────────┘          │
│                    ▼                    │
│          ┌─────────────────┐            │
│          │ Wellness Score  │            │
│          │  Calculation    │            │
│          └────────┬────────┘            │
│                   ▼                     │
│          ┌─────────────────┐            │
│          │     Advice      │            │
│          │   Generation    │            │
│          │    (Ollama)     │            │
│          └─────────────────┘            │
└─────────────────┬───────────────────────┘
                  │
                  ▼
         ┌────────────────┐
         │ Langfuse Traces│  ← Observability
         └────────────────┘
                  │
                  ▼
         ┌────────────────┐
         │   REST API     │
         │   Response     │
         └────────────────┘
```

## 📁 Project Structure

```
AI Wellness Coach/
├── backend/              # Complete backend implementation ✅
│   ├── src/
│   │   ├── api/         # FastAPI REST endpoints
│   │   ├── langgraph/   # LangGraph workflow & nodes
│   │   ├── ollama/      # Ollama client
│   │   ├── stt/         # Whisper speech-to-text
│   │   ├── langfuse/    # Observability & tracing
│   │   ├── prompts/     # Prompt templates
│   │   └── evaluation/  # Metrics & evaluation
│   ├── tests/           # Unit tests
│   ├── run_demo.py      # CLI demo script
│   ├── requirements.txt
│   ├── setup.sh         # Automated setup
│   └── README.md        # Backend documentation
│
├── frontend/            # Frontend (planned)
│   └── README.md        # Frontend roadmap
│
└── README.md           # This file
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+**
2. **Ollama** - Install from [https://ollama.com](https://ollama.com)
3. **FFmpeg** (for audio processing)

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd "AI Wellness Coach"

# Navigate to backend
cd backend

# Run automated setup (recommended)
./setup.sh

# Or manual setup:
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### Start Ollama

```bash
# Start Ollama daemon
ollama serve

# In another terminal, pull models
ollama pull llama3
```

### Run the API Server

```bash
cd backend
source .venv/bin/activate

# Start FastAPI server
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

Visit:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/

### Test with CLI

```bash
cd backend

# Analyze text
python run_demo.py --text "I slept 6 hours and feel anxious today."

# Record audio (10 seconds)
python run_demo.py --record --duration 10

# Analyze audio file
python run_demo.py --audio sample.wav
```

## 📊 What's Implemented

### ✅ Complete Backend (All Features from Spec)

| Component | Status | Description |
|-----------|--------|-------------|
| **LangGraph Workflow** | ✅ Complete | Graph-based orchestration with parallel nodes |
| **Whisper STT** | ✅ Complete | Both OpenAI Whisper & faster-whisper support |
| **Ollama Integration** | ✅ Complete | Local LLM client with streaming |
| **Emotion Detection** | ✅ Complete | Primary/secondary emotions, valence, arousal |
| **Habit Summarization** | ✅ Complete | Extracts sleep, exercise, diet, mental health |
| **Wellness Score** | ✅ Complete | 0-100 score with component breakdown |
| **Advice Generation** | ✅ Complete | Personalized, actionable tips |
| **Langfuse Tracing** | ✅ Complete | Full observability & performance tracking |
| **REST API** | ✅ Complete | FastAPI with 7+ endpoints |
| **Evaluation Metrics** | ✅ Complete | WER, F1, latency, consistency testing |
| **Prompt Templates** | ✅ Complete | Versioned prompts with JSON output |
| **Error Handling** | ✅ Complete | Graceful degradation throughout |
| **Unit Tests** | ✅ Complete | Core functionality tested |
| **Documentation** | ✅ Complete | README + docstrings |

### 🚧 Frontend (Planned)

- [ ] React UI with audio recording
- [ ] Emotion visualization
- [ ] Wellness dashboard
- [ ] History tracking
- [ ] Feedback system

See `frontend/README.md` for details.

## 🔌 API Examples

### Analyze Audio
```bash
curl -X POST http://localhost:8000/api/v1/analyze/audio \
  -F "audio_file=@recording.wav" \
  -F "user_id=user123"
```

### Analyze Text
```bash
curl -X POST http://localhost:8000/api/v1/analyze/text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I feel anxious and only slept 5 hours",
    "user_id": "user123"
  }'
```

### Submit Feedback
```bash
curl -X POST http://localhost:8000/api/v1/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc-123",
    "empathy_rating": 5,
    "helpfulness_rating": 4,
    "actionability_rating": 5
  }'
```

## 📈 Example Output

```json
{
  "session_id": "demo-123",
  "transcript": "I only slept 5 hours and feel anxious",
  "emotion": {
    "emotion": "anxious",
    "secondary": ["tired"],
    "valence": -0.4,
    "arousal": 0.6,
    "confidence": 0.85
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
        "action": "Aim for 7-8 hours tonight",
        "why": "Reduces anxiety and improves mood"
      }
    ],
    "motivation": "Small steps lead to big changes."
  }
}
```

## 🧪 Testing

```bash
cd backend

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_wellness_coach.py::TestMetrics -v
```

## ⚙️ Configuration

Edit `backend/.env`:

```bash
# Ollama
OLLAMA_API_URL=http://localhost:11434
MODEL_ADVICE=llama3
MODEL_EMOTION=llama3
MODEL_SUMMARIZER=llama3

# Whisper
WHISPER_MODEL=base
WHISPER_DEVICE=cpu

# Langfuse (optional)
LANGFUSE_SECRET_KEY=sk-lf-your-secret-key-here
LANGFUSE_PUBLIC_KEY=pk-lf-your-public-key-here
LANGFUSE_BASE_URL=http://localhost:3000

# API
API_HOST=0.0.0.0
API_PORT=8000
```

## 🔒 Privacy & Security

- ✅ **100% Local** - All processing happens on your machine
- ✅ **No Data Sent** - Transcripts never leave your device (unless Langfuse enabled)
- ✅ **Optional Observability** - Langfuse can be disabled
- ✅ **Transparent** - All code is open source

**Disclaimer**: This is a wellness coach, not a medical diagnostic tool. For clinical concerns, please consult a healthcare professional.

## 📚 Technologies Used

- **LangGraph** - Workflow orchestration
- **Ollama** - Local LLM inference
- **Whisper** - Speech-to-text
- **Langfuse** - Observability & tracing
- **FastAPI** - REST API framework
- **scikit-learn** - Evaluation metrics
- **NumPy/SciPy** - Audio processing

## 🗺️ Roadmap

### Phase 1: Backend ✅ (Current)
- [x] Complete LangGraph implementation
- [x] All wellness features (emotion, habits, score, advice)
- [x] REST API with all endpoints
- [x] Evaluation metrics
- [x] Unit tests & documentation

### Phase 2: Frontend (Next)
- [ ] React UI with Tailwind CSS
- [ ] Audio recording interface
- [ ] Real-time visualization
- [ ] User authentication
- [ ] Session history

### Phase 3: Advanced Features
- [ ] Database integration for user history
- [ ] RAG with health knowledge base
- [ ] Multi-language support
- [ ] Docker deployment
- [ ] Mobile app (React Native)

## 🤝 Contributing

Contributions are welcome! Areas that need help:

1. **Frontend Development** - Build the React UI
2. **Model Fine-tuning** - Improve emotion detection
3. **Evaluation** - Add more test cases
4. **Documentation** - Improve guides
5. **Features** - RAG, multi-language, etc.

## 📄 License

MIT License - See LICENSE file

## 🙏 Acknowledgements

- OpenAI for Whisper
- Ollama team for local LLM runtime
- LangChain/LangGraph for orchestration
- Langfuse for observability

---

**Built with ❤️ for privacy-first wellness and mental health support**

**Status**: Backend 100% Complete | Frontend Planned | Ready for Development

