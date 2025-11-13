# AI Wellness Coach - Frontend

Modern React TypeScript frontend for the AI Wellness Coach application with soft, calming colors.

## Features

✅ **Text Analysis** - Type your wellness check-in
✅ **Audio Recording** - Record your voice directly in the browser
✅ **Audio Upload** - Upload pre-recorded audio files
✅ **Real-time Analysis** - Get instant wellness insights
✅ **Visual Dashboard** - Beautiful charts and visualizations
✅ **Feedback System** - Rate and provide feedback on analysis
✅ **Responsive Design** - Works on desktop, tablet, and mobile
✅ **Soft Color Palette** - Calming purples, teals, and corals

## Technology Stack

- **React** 19.2.0 with TypeScript
- **Axios** for API communication
- **Recharts** for data visualization
- **React Icons** for beautiful icons
- **CSS Variables** for theming

## Getting Started

### Prerequisites

- Node.js 16+ and npm
- Backend API running on `http://localhost:8000`

### Installation

```bash
cd wellness-coach-ui
npm install
```

### Running the App

```bash
npm start
```

The app will open at `http://localhost:3000`

### Build for Production

```bash
npm run build
```

## Project Structure

```
wellness-coach-ui/
├── src/
│   ├── components/
│   │   ├── InputPanel.tsx      # Text/Audio input component
│   │   ├── ResultsDisplay.tsx  # Analysis results visualization
│   │   └── FeedbackPanel.tsx   # User feedback component
│   ├── services/
│   │   └── api.ts              # API service layer
│   ├── App.tsx                 # Main application component
│   ├── App.css                 # Soft color theme and styles
│   └── index.tsx               # Entry point
├── public/
│   └── index.html
└── package.json
```

## Color Palette

The app uses a soft, calming color palette:

- **Primary**: Soft Purple (#9B87C7)
- **Secondary**: Soft Teal (#87C7B7)
- **Accent**: Soft Coral (#F4A5A5)
- **Success**: Soft Green (#A8D5BA)
- **Warning**: Soft Yellow (#FFD89B)

## API Integration

The frontend connects to the backend API at `http://localhost:8000` with the following endpoints:

- `POST /api/v1/analyze/text` - Analyze text input
- `POST /api/v1/analyze/audio` - Analyze audio file
- `POST /api/v1/feedback` - Submit user feedback
- `GET /api/v1/config` - Get backend configuration
- `GET /` - Health check

## Features in Detail

### Input Methods

1. **Text Input**
   - Type your wellness check-in
   - Character counter
   - Example prompts

2. **Audio Recording**
   - Browser-based recording
   - Real-time timer
   - Automatic WAV conversion

3. **Audio Upload**
   - Support for various audio formats
   - File size display
   - Easy re-selection

### Analysis Results

- **Wellness Score** (0-100) with breakdown
- **Emotion Detection** with valence and arousal
- **Habit Analysis** with strengths and concerns
- **Personalized Advice** with actionable tips
- **Performance Metrics** showing analysis time

### Visualizations

- Radar chart for wellness profile
- Bar chart for score components
- Progress bars for emotion metrics
- Color-coded status indicators

## Environment Variables

Create a `.env` file:

```env
REACT_APP_API_URL=http://localhost:8000
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+

## Privacy

- All processing happens locally
- No data sent to external servers
- Audio never leaves your device
- Optional feedback is anonymous

## Troubleshooting

### Backend Connection Issues

If you see "Backend Offline":

1. Ensure backend is running: `python -m uvicorn src.api.main:app --reload`
2. Check backend is on `http://localhost:8000`
3. Verify no CORS errors in browser console

### Audio Recording Not Working

1. Grant microphone permissions in browser
2. Use HTTPS or localhost (required for getUserMedia)
3. Check browser console for errors

### Build Errors

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## Development

### Adding New Features

1. Create component in `src/components/`
2. Add API methods in `src/services/api.ts`
3. Update `App.tsx` to integrate
4. Follow existing color scheme in `App.css`

### Styling Guidelines

- Use CSS variables from `:root`
- Follow card-based layout
- Maintain soft color palette
- Ensure responsive design
- Add hover states for interactivity

## License

MIT License - See LICENSE file

---

**Made with 💜 for better wellness**

