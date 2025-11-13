# AI Wellness Coach - Frontend

React-based frontend for the AI Wellness Coach application.

## 🚧 Coming Soon

The frontend is planned to include:

- **Voice Recording Interface** - Record audio check-ins
- **Real-time Transcription Display** - See what you said
- **Emotion Visualization** - Visual representation of detected emotions
- **Wellness Dashboard** - Track your wellness score over time
- **Personalized Advice Display** - Easy-to-read tips and motivation
- **Feedback System** - Rate the quality of advice
- **History View** - Review past check-ins and progress

## 🎨 Planned Tech Stack

- **React** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **Axios** - API communication
- **WebRTC** - Audio recording

## 📋 API Integration

The frontend will consume the following backend endpoints:

### POST /api/v1/analyze/audio
Upload audio and get wellness analysis

### POST /api/v1/analyze/text  
Analyze text directly (for testing)

### POST /api/v1/feedback
Submit user feedback

### GET /api/v1/config
Get current configuration

## 🚀 Quick Start (Placeholder)

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start

# Build for production
npm run build
```

## 🔗 Backend Connection

Configure API base URL in `.env`:
```
REACT_APP_API_URL=http://localhost:8000
```

## 📱 Planned Features

### Phase 1 (MVP)
- [ ] Audio recording button
- [ ] Display transcription
- [ ] Show emotion analysis
- [ ] Display wellness score with components
- [ ] Show personalized advice
- [ ] Basic styling

### Phase 2 (Enhanced)
- [ ] User authentication
- [ ] Session history
- [ ] Wellness score trends graph
- [ ] Export data as PDF
- [ ] Dark mode
- [ ] Responsive design

### Phase 3 (Advanced)
- [ ] Multi-language support
- [ ] Voice feedback (TTS)
- [ ] Habit tracking calendar
- [ ] Social sharing (anonymized)
- [ ] Progressive Web App (PWA)

## 🎯 Current Focus

The current implementation focuses on completing the **backend first** to ensure:
- All API endpoints are ready
- LangGraph workflow is complete
- Ollama integration works
- Langfuse tracing is functional
- All evaluation metrics are implemented

The frontend will be developed once the backend is stable and fully tested.

## 🤝 Contributing

If you'd like to help build the frontend:
1. Familiarize yourself with the backend API (see backend/README.md)
2. Check the API documentation at http://localhost:8000/docs
3. Follow React best practices
4. Ensure responsive design
5. Add unit tests for components

---

**For now, use the backend CLI demo or API directly:**

```bash
# Backend CLI
cd backend
python run_demo.py --text "I feel anxious today"

# Or use curl
curl -X POST http://localhost:8000/api/v1/analyze/text \
  -H "Content-Type: application/json" \
  -d '{"text": "I feel anxious today"}'
```

