# Assignment Coverage — AI Wellness Coach

This document maps the assignment requirements (1–8) to what’s implemented in the project, what’s partial, and what’s missing, with evidence and exact next steps to reach full compliance.

## Summary

- Domain: Wellness Coaching (voice-first, local, privacy-first)
- Categories chosen: NLP + Speech Recognition
- Sub-tasks implemented: STT, Emotion Detection, Habit Summarization, Wellness Score, Advice Generation
- APIs used: Ollama (local LLMs) + Faster-Whisper + FastAPI + optional Langfuse
- LLMOps: Tracing, latency capture, metrics utilities (WER, F1, etc.) — needs a dataset-driven evaluation run
- Fine-tuning: Not implemented yet — recommended plan below (HF/Transformers small classifier)

---

## Requirement-by-requirement status

1) Select a domain
- Status: Done
- Domain: Wellness Coach (mental/physical well-being, habits, empathy)
- Evidence: `README.md`, `backend/README.md`, `src/langgraph_def/*`, `src/prompts/templates.py`

2) Choose two categories (NLP, CV, Speech Recognition)
- Status: Done (NLP + Speech Recognition)
- Evidence:
  - Speech: `backend/src/stt/whisper_stt.py` (Faster-Whisper)
  - NLP: Emotion, Summarization, Advice via Ollama (`backend/src/langgraph_def/nodes.py`)

3) At least 5 sub-tasks across chosen categories
- Status: Done (5)
  - Speech Recognition: Transcription (Whisper) → `transcription_node`
  - NLP:
    - Emotion Detection → `emotion_detection_node`
    - Habit Summarization → `habit_summarization_node`
    - Wellness Score (rule-based) → `wellness_score_node`
    - Advice Generation → `advice_generation_node`
- Evidence: `backend/src/langgraph_def/graph_def.py`, `backend/src/langgraph_def/nodes.py`

4) Identify appropriate models (LLM/SLM) to implement the sub-tasks
- Status: Done
  - STT: Faster-Whisper
  - NLP (local): Ollama models via env (`MODEL_EMOTION`, `MODEL_SUMMARIZER`, `MODEL_ADVICE`)
  - Evidence: `backend/src/ollama/client.py`, `backend/src/langgraph_def/nodes.py`, `backend/README.md`, `backend/MODEL_UPDATE_DEEPSEEK.md`

5) Ensure sub-tasks are cohesive toward a unified objective
- Status: Done
- Orchestration: LangGraph workflow from audio/text → emotions/habits → score → advice
- Conditional entry: starts from audio or direct text
- Evidence: `backend/src/langgraph_def/graph_def.py` (StateGraph, conditional entry, edges)

6) Use relevant APIs and build an interactive, demonstrable application
- Status: Done
  - API: FastAPI endpoints
    - `/` health
    - `/api/v1/analyze/audio`
    - `/api/v1/analyze/text`
    - `/api/v1/feedback`
    - `/api/v1/models`, `/api/v1/config`
  - Local LLM API: Ollama HTTP
  - STT API: Faster-Whisper Python
  - Interactivity: CLI demo (`backend/run_demo.py`) and React UI scaffold (`frontend/wellness-coach-ui`)
- Evidence: `backend/src/api/main.py`, `backend/tests/test_api.py`, `backend/run_demo.py`, `frontend/wellness-coach-ui/src/services/api.ts`

7) Apply LLMOps principles and measure at least 5 relevant metrics
- Status: Partial
  - Implemented capabilities:
    - Tracing/observability via Langfuse wrapper (toggleable): `backend/src/langfuse/instrumentation.py` used by nodes
    - Per-node latency captured and returned (latencies dict)
    - Metrics implemented: WER/CER, Emotion classification P/R/F1/Accuracy, Valence/Arousal MAE/RMSE/Correlation, Wellness score MAE/RMSE/Correlation/MAPE, Advice quality averages, Consistency checks
      - Evidence: `backend/src/evaluation/metrics.py` + unit tests `backend/tests/test_wellness_coach.py`
  - Gap: No dataset-run script wired to actually compute and report “5+ metrics” on a labeled dataset

8) Choose a dataset and fine-tune a model; demonstrate the fine-tuned model
- Status: Missing
  - No dataset present; no fine-tune script; no saved fine-tuned weights; no path to use a fine-tuned model in runtime

---

## What’s already strong (exceeds the bar)
- Clean LangGraph orchestration with clear node boundaries
- Robust JSON parsing for LLM outputs (`parse_json_response`)
- FastAPI endpoints with Pydantic models and tests
- Local-first runtime: Whisper + Ollama
- Tracing hooks for Langfuse (can be disabled if keys not set)

---

## Exact next steps to fully satisfy items 7 and 8

A) Dataset-driven evaluation run (covers “measure at least 5 metrics”)
1. Pick small public datasets:
   - Emotion (text): GoEmotions (single-label subset) or DailyDialog emotion labels
   - Transcription: Librispeech dev-clean (tiny subset) or any small speech set
   - Advice quality: Use `/api/v1/feedback` to collect a few human ratings, or include a small CSV for demo
2. Add `backend/scripts/evaluate.py` to:
   - Run STT on N audio files → compute WER/CER
   - Run emotion node on labeled texts → compute accuracy/precision/recall/F1
   - Aggregate per-node latencies across runs (mean/median/p95)
   - Optionally compute valence/arousal metrics if labels available
   - Output a JSON + pretty text report, and optionally log a Langfuse trace named `eval.run`
3. Add a short section in `backend/README.md` describing how to run and where the report is saved

B) Fine-tune and demonstrate a model (emotion classification)
1. Fine-tune a small HF model (e.g., DistilBERT) on GoEmotions (single-label) in `backend/scripts/fine_tune_emotion.py` using `datasets` + `transformers`
2. Save artifacts to `backend/models/emotion_distilbert/`
3. Add `backend/src/models/emotion_hf.py` with an inference wrapper (HF pipeline("text-classification"))
4. Update `emotion_detection_node` to use HF model if `FINE_TUNED_EMOTION_MODEL_DIR` env var is set; else fallback to Ollama
5. Demo:
   - Run the node with both paths (Ollama vs. fine-tuned HF) on a few texts
   - Include a quick evaluation (accuracy/F1) on a tiny labeled validation split

These steps are scoped to keep risk low and avoid breaking existing API behavior.

---

## Evidence pointers (files to show reviewers)
- Workflow and nodes: `backend/src/langgraph_def/graph_def.py`, `backend/src/langgraph_def/nodes.py`
- LLM client: `backend/src/ollama/client.py`
- STT: `backend/src/stt/whisper_stt.py`
- Prompts: `backend/src/prompts/templates.py`
- Observability: `backend/src/langfuse/instrumentation.py`
- API: `backend/src/api/main.py`
- Metrics: `backend/src/evaluation/metrics.py`
- Tests: `backend/tests/test_api.py`, `backend/tests/test_wellness_coach.py`
- CLI: `backend/run_demo.py`

---

## Optional runner notes (for a quick demo)
```bash
# Backend API
cd "backend"
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# CLI (text-only quick test)
python run_demo.py --text "I slept 5 hours and feel anxious."

# Optional: pull a model
ollama pull llama3
```

---

## One-paragraph summary for the submission
AI Wellness Coach is a local, voice-first wellness assistant that transcribes short check-ins (Whisper), detects emotions and habits (Ollama LLMs), computes a transparent wellness score, and generates empathetic advice, orchestrated by LangGraph and traced with Langfuse. The backend exposes a clean FastAPI, a CLI demo, robust JSON parsing, and a metrics module supporting WER, F1, latency, and more. To fully meet the assignment’s evaluation and fine-tuning requirements, add a small dataset-driven evaluation script and fine-tune a compact HF classifier for emotion; wire it behind an environment variable so runtime can switch between the fine-tuned model and Ollama.

