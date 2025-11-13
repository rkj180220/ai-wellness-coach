# 🚀 Quick Start Guide - AI Wellness Coach Frontend

## Complete Setup (5 minutes)

### Step 1: Start Backend (Terminal 1)

```bash
cd "/Users/ramkumarjayakumar/Dev/AI Wellness Coach/backend"
source .venv/bin/activate
python -m uvicorn src.api.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Start Frontend (Terminal 2)

```bash
cd "/Users/ramkumarjayakumar/Dev/AI Wellness Coach/frontend/wellness-coach-ui"
npm start
```

The app will automatically open at `http://localhost:3000`

---

## ✅ What You'll See

### Homepage
- Beautiful gradient header with wellness coach logo
- Three input options (Text, Record, Upload)
- Feature cards explaining capabilities
- Status indicator showing backend connection

### Features Available

1. **Text Analysis** 📝
   - Type your wellness check-in
   - Get instant analysis
   - See wellness score and breakdown

2. **Audio Recording** 🎤
   - Click "Start Recording"
   - Speak for 10-30 seconds
   - Automatic transcription and analysis

3. **Audio Upload** 📤
   - Upload pre-recorded audio
   - Supports WAV, MP3, M4A
   - Full analysis just like live recording

---

## 📊 Analysis Results Include

✅ **Wellness Score** (0-100)
- Sentiment component (0-30)
- Valence score (0-25) 
- Habit quality (0-25)
- Stress level (0-20)

✅ **Emotion Detection**
- Primary emotion with emoji
- Secondary emotions
- Valence (positive/negative)
- Arousal (energy level)

✅ **Habit Analysis**
- Identified habits with status (✅❌➖)
- Strengths and concerns
- Detailed summary

✅ **Personalized Advice**
- 3-5 actionable tips
- Why each tip matters
- Motivational message
- Resources (if applicable)

✅ **Visual Charts**
- Radar chart showing wellness profile
- Bar chart breaking down scores
- Progress bars for emotions

✅ **Feedback System**
- Rate empathy (1-5 stars)
- Rate helpfulness (1-5 stars)
- Rate actionability (1-5 stars)
- Optional comments

---

## 🎨 Color Theme

The UI uses soft, calming colors:

- **Purple** - Primary actions and headers
- **Teal** - Secondary elements
- **Coral** - Accents and highlights
- **Green** - Positive/success states
- **Yellow** - Warnings/neutral
- **Soft gradients** throughout

---

## 🔧 Troubleshooting

### "Backend Offline" Error

**Problem**: Red indicator says "Backend Offline"

**Solution**:
```bash
# In backend terminal:
cd backend
source .venv/bin/activate
python -m uvicorn src.api.main:app --reload
```

Check: http://localhost:8000/docs should show API documentation

### Audio Recording Not Working

**Problem**: Can't record audio

**Solutions**:
1. Grant microphone permission in browser
2. Use Chrome/Firefox (Safari may have issues)
3. Ensure you're on localhost or HTTPS

### CORS Errors

**Problem**: Console shows CORS errors

**Solution**: Backend already has CORS enabled for localhost:3000. If still seeing errors:
```bash
# Restart backend
# Restart frontend
```

---

## 📱 Testing the App

### Quick Test Flow

1. **Open** http://localhost:3000
2. **Check** status indicator is green "Backend Online"
3. **Type** in text box: "I slept 6 hours and feel anxious"
4. **Click** "Analyze Wellness"
5. **Wait** ~5-10 seconds for analysis
6. **View** results with score, emotion, habits, advice
7. **Scroll** down to see charts
8. **Rate** the analysis with 5 stars
9. **Submit** feedback

### Test with Different Inputs

**Positive Input**:
```
I slept 8 hours, had a great workout, eating healthy, and feeling energetic!
```

**Negative Input**:
```
I only slept 4 hours, skipped exercise, feeling stressed and anxious about work.
```

**Mixed Input**:
```
Slept well but worried about deadlines. Exercised this morning which helped.
```

---

## 🎯 What Works

✅ Text input with instant analysis
✅ Real-time emotion detection
✅ Wellness scoring with breakdown
✅ Visual charts (radar + bar)
✅ Personalized advice generation
✅ Feedback submission
✅ Responsive design (desktop/tablet/mobile)
✅ Backend health monitoring
✅ Error handling
✅ Loading states

---

## 🚧 Known Limitations

1. **Audio Analysis**: Requires Ollama models to be running
2. **First Analysis**: May take 10-15s as models load
3. **Microphone**: Requires browser permissions
4. **File Size**: Audio files should be < 10MB

---

## 📚 Next Steps

1. ✅ Frontend is complete and running
2. ✅ Backend API is integrated
3. ✅ All features are functional

**Ready to use!** 🎉

Open http://localhost:3000 and start your wellness journey!

---

## 💡 Tips

- Use clear, descriptive language in text input
- Speak naturally when recording
- Try different emotional states to see varied results
- Check the radar chart to visualize your wellness profile
- Submit feedback to help improve the system

---

**Enjoy your AI Wellness Coach! 💜**

