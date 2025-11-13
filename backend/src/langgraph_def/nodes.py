print("✅✅✅ LOADING LANGGRAPH NODES (NOVEMBER 13, 2025) ✅✅✅")

"""
LangGraph node implementations for the wellness coach workflow.
"""
import os
import json
import time
from typing import Dict, Any, TypedDict
import logging

from ..ollama.client import OllamaClient
from ..prompts.templates import get_prompt, get_system_message
from ..langfuse.instrumentation import get_langfuse
from ..utils import parse_json_response

logger = logging.getLogger('src.api.main')

class WellnessState(TypedDict, total=False):
    """State object passed between nodes in the graph."""
    # Input
    audio_path: str
    transcript: str
    session_id: str
    user_id: str

    # Intermediate results
    emotion: Dict[str, Any]
    habits: Dict[str, Any]
    wellness_components: Dict[str, float]

    # Final outputs
    wellness_score: float
    advice: Dict[str, Any]

    # Metadata
    errors: list
    latencies: Dict[str, float]


def transcription_node(state: WellnessState) -> WellnessState:
    """
    Node 1: Transcribe audio to text using Whisper.

    Args:
        state: Current workflow state with audio_path

    Returns:
        Updated state with transcript
    """
    from ..stt.whisper_stt import get_whisper_transcriber

    start_time = time.time()
    session_id = state.get("session_id")

    try:
        audio_path = state.get("audio_path")
        if not audio_path:
            raise ValueError("No audio_path in state")

        # Transcribe
        transcriber = get_whisper_transcriber()
        result = transcriber.transcribe(audio_path)

        state["transcript"] = result["text"]

        # Log to Langfuse
        latency_ms = (time.time() - start_time) * 1000
        state.setdefault("latencies", {})["transcription"] = latency_ms

        get_langfuse().trace_node_execution(
            node_name="transcription",
            input_data={"audio_path": audio_path},
            output_data={"transcript": result["text"][:200], "language": result["language"]},
            latency_ms=latency_ms,
            session_id=session_id,
        )

    except Exception as e:
        state.setdefault("errors", []).append(f"Transcription error: {str(e)}")
        state["transcript"] = ""

    logger.info(f"Transcription Node - State: {state}")
    return state


def emotion_detection_node(state: WellnessState, ollama_client: OllamaClient) -> WellnessState:
    """
    Node 2: Detect emotions from transcript.

    Args:
        state: Current workflow state with transcript
        ollama_client: Ollama client instance injected by the graph.

    Returns:
        Updated state with emotion data
    """
    start_time = time.time()
    session_id = state.get("session_id")

    try:
        transcript = state.get("transcript", "")
        if not transcript:
            raise ValueError("No transcript available")

        # Get prompt
        prompt = get_prompt("emotion_v1", transcript=transcript)

        # Call Ollama via injected client
        model = os.getenv("MODEL_EMOTION", "llama3")

        response = ollama_client.generate(
            model=model,
            prompt=prompt,
            system=get_system_message("wellness"),
            temperature=0.3,
            max_tokens=300,
            format="json",  # Tell Ollama to return JSON
        )

        # Check for Ollama errors
        if response.get("error"):
            raise ValueError(f"Ollama error: {response['error']}")

        # Parse JSON response using helper function
        response_text = response.get("text", "{}")

        default_emotion = {
            "emotion": "neutral",
            "secondary": [],
            "valence": 0.0,
            "arousal": 0.5,
            "confidence": 0.5,
        }

        emotion_data = parse_json_response(response_text, "emotion_detection", default_emotion)

        # Validate and set defaults
        emotion_data.setdefault("emotion", "neutral")
        emotion_data.setdefault("secondary", [])
        emotion_data.setdefault("valence", 0.0)
        emotion_data.setdefault("arousal", 0.5)
        emotion_data.setdefault("confidence", 0.5)

        state["emotion"] = emotion_data

        # Log to Langfuse
        latency_ms = (time.time() - start_time) * 1000
        state.setdefault("latencies", {})["emotion_detection"] = latency_ms

        get_langfuse().trace_generation(
            name="emotion_detection",
            model=model,
            prompt=prompt[:200],
            completion=response_text,
            latency_ms=latency_ms,
            metadata={"emotion": emotion_data.get("emotion")},
            session_id=session_id,
        )

    except Exception as e:
        state.setdefault("errors", []).append(f"Emotion detection error: {str(e)}")
        state["emotion"] = {
            "emotion": "unknown",
            "secondary": [],
            "valence": 0.0,
            "arousal": 0.5,
            "confidence": 0.0,
        }

    logger.info(f"Emotion Detection Node - State: {state}")
    return state


def habit_summarization_node(state: WellnessState, ollama_client: OllamaClient) -> WellnessState:
    """
    Node 3: Summarize habits from transcript.

    Args:
        state: Current workflow state with transcript
        ollama_client: An instance of the Ollama client.

    Returns:
        Updated state with habits data
    """
    logger.info("--- Entering Habit Summarization Node ---")
    start_time = time.time()
    session_id = state.get("session_id")

    try:
        transcript = state.get("transcript", "")
        if not transcript:
            raise ValueError("No transcript available")

        prompt = get_prompt("summary_v1", transcript=transcript)
        logger.info(f"Habit prompt (first 100 chars): {prompt[:100]}")

        model = os.getenv("MODEL_SUMMARIZER", "llama3")
        response = ollama_client.generate(
            model=model,
            prompt=prompt,
            system=get_system_message("wellness"),
            temperature=0.5,
            max_tokens=500,
            format="json",
        )
        logger.info(f"Ollama response for habit: {response}")

        # Check for Ollama errors
        if response.get("error"):
            raise ValueError(f"Ollama error: {response['error']}")

        # Parse JSON response using helper function
        response_text = response.get("text", "{}")

        default_habits = {
            "habits": [],
            "concerns": [],
            "strengths": [],
            "summary": "Unable to extract habits.",
        }

        habits_data = parse_json_response(response_text, "habit_summarization", default_habits)

        # Fill in missing fields with defaults
        habits_data.setdefault("habits", [])
        habits_data.setdefault("concerns", [])
        habits_data.setdefault("strengths", [])
        habits_data.setdefault("summary", "")

        state["habits"] = habits_data

        # Log to Langfuse
        latency_ms = (time.time() - start_time) * 1000
        state.setdefault("latencies", {})["habit_summarization"] = latency_ms

        get_langfuse().trace_generation(
            name="habit_summarization",
            model=model,
            prompt=prompt[:200],
            completion=response_text,
            latency_ms=latency_ms,
            metadata={"habit_count": len(habits_data.get("habits", []))},
            session_id=session_id,
        )

    except Exception as e:
        state.setdefault("errors", []).append(f"Habit summarization error: {str(e)}")
        state["habits"] = {
            "habits": [],
            "concerns": [],
            "strengths": [],
            "summary": "",
        }

    logger.info(f"Habit Summarization Node - State: {state}")
    return state


def wellness_score_node(state: WellnessState) -> WellnessState:
    """
    Node 4: Calculate wellness score.

    Args:
        state: Current workflow state with emotion and habits

    Returns:
        Updated state with wellness_score
    """
    start_time = time.time()

    try:
        emotion = state.get("emotion", {})
        habits = state.get("habits", {})

        # Calculate component scores
        # Sentiment score (0-30) based on valence
        valence = emotion.get("valence", 0.0)
        sentiment_score = ((valence + 1) / 2) * 30  # Convert -1..1 to 0..30

        # Valence score (0-25)
        valence_score = ((valence + 1) / 2) * 25

        # Habit score (0-25) based on positive vs negative habits
        habit_list = habits.get("habits", [])
        if habit_list:
            positive_habits = sum(1 for h in habit_list if h.get("status") == "positive")
            total_habits = len(habit_list)
            habit_score = (positive_habits / total_habits) * 25 if total_habits > 0 else 12.5
        else:
            habit_score = 12.5  # Neutral if no habits

        # Stress score (0-20) - inverse of arousal + negative valence
        arousal = emotion.get("arousal", 0.5)
        stress_level = arousal if valence < 0 else arousal * 0.5
        stress_score = (1 - stress_level) * 20

        # Total wellness score
        wellness_score = round(sentiment_score + valence_score + habit_score + stress_score)
        wellness_score = max(0, min(100, wellness_score))  # Clamp to 0-100

        state["wellness_score"] = wellness_score
        state["wellness_components"] = {
            "sentiment_score": round(sentiment_score, 1),
            "valence_score": round(valence_score, 1),
            "habit_score": round(habit_score, 1),
            "stress_score": round(stress_score, 1),
        }

        # Log to Langfuse
        latency_ms = (time.time() - start_time) * 1000
        state.setdefault("latencies", {})["wellness_score"] = latency_ms

        get_langfuse().trace_node_execution(
            node_name="wellness_score",
            input_data={"emotion": emotion, "habits": habits},
            output_data={"score": wellness_score, "components": state["wellness_components"]},
            latency_ms=latency_ms,
            session_id=state.get("session_id"),
        )

    except Exception as e:
        state.setdefault("errors", []).append(f"Wellness score error: {str(e)}")
        state["wellness_score"] = 50.0
        state["wellness_components"] = {
            "sentiment_score": 15.0,
            "valence_score": 12.5,
            "habit_score": 12.5,
            "stress_score": 10.0,
        }

    logger.info(f"Wellness Score Node - State: {state}")
    return state


def advice_generation_node(state: WellnessState, ollama_client: OllamaClient) -> WellnessState:
    """
    Node 5: Generate personalized advice.

    Args:
        state: Current workflow state with all previous data
        ollama_client: Ollama client instance injected by the graph.

    Returns:
        Updated state with advice
    """
    start_time = time.time()
    session_id = state.get("session_id")

    try:
        transcript = state.get("transcript", "")
        emotion = state.get("emotion", {})
        habits = state.get("habits", {})
        wellness_score = state.get("wellness_score", 50)

        # Get prompt
        prompt = get_prompt(
            "advice_v1",
            transcript=transcript,
            emotion=json.dumps(emotion),
            habits=json.dumps(habits),
            wellness_score=wellness_score,
        )

        # Call Ollama via injected client
        model = os.getenv("MODEL_ADVICE", "llama3")

        response = ollama_client.generate(
            model=model,
            prompt=prompt,
            system=get_system_message("wellness"),
            temperature=0.3,
            max_tokens=300,
            format="json",
        )

        # Check for Ollama errors
        if response.get("error"):
            raise ValueError(f"Ollama error: {response['error']}")

        # Parse JSON response
        response_text = response.get("text", "{}")

        default_advice = {
            "tips": [{"category": "general", "action": "Take a few deep breaths", "why": "Helps reduce stress"}],
            "motivation": "Keep taking care of yourself, one step at a time.",
            "disclaimer": "",
            "resources": [],
        }

        advice_data = parse_json_response(response_text, "advice_generation", default_advice)

        # Fill in missing fields with defaults
        advice_data.setdefault("tips", [])
        advice_data.setdefault("motivation", "Keep going, you're doing great!")
        advice_data.setdefault("disclaimer", "")
        advice_data.setdefault("resources", [])

        state["advice"] = advice_data

        # Log to Langfuse
        latency_ms = (time.time() - start_time) * 1000
        state.setdefault("latencies", {})["advice_generation"] = latency_ms

        get_langfuse().trace_generation(
            name="advice_generation",
            model=model,
            prompt=prompt,
            completion=response_text,
            latency_ms=latency_ms,
            metadata={"tip_count": len(advice_data.get("tips", []))},
            session_id=session_id,
            user_id=state.get("user_id"),
        )

    except Exception as e:
        state.setdefault("errors", []).append(f"Advice generation error: {str(e)}")
        state["advice"] = {
            "tips": [],
            "motivation": "Keep going, you're doing great!",
            "disclaimer": "",
            "resources": [],
        }

    logger.info(f"Advice Generation Node - State: {state}")
    return state
