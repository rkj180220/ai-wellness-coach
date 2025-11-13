"""
Demo script to run the wellness coach workflow from command line.
"""
import argparse
import os
import sys
import json
from pathlib import Path

# Add parent directory to path so we can import src package
sys.path.insert(0, str(Path(__file__).parent))

from src.langgraph_def.graph_def import run_wellness_workflow_sync
from src.utils import save_audio_to_file
import numpy as np
import sounddevice as sd
from dotenv import load_dotenv


def record_audio(duration: int = 10, samplerate: int = 16000) -> np.ndarray:
    """Record audio from microphone."""
    print(f"\n🎙️  Recording for {duration} seconds... Speak now!")
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='float32')
    sd.wait()
    print("✅ Recording complete.\n")
    return np.squeeze(audio)


def print_results(result: dict):
    """Pretty print the workflow results."""
    print("\n" + "="*60)
    print("WELLNESS COACH ANALYSIS RESULTS")
    print("="*60)

    # Transcript
    transcript = result.get("transcript", "")
    print(f"\n📝 Transcript:\n{transcript}\n")

    # Emotion
    emotion = result.get("emotion", {})
    print(f"😊 Emotion: {emotion.get('emotion', 'N/A')}")
    if emotion.get('secondary'):
        print(f"   Secondary: {', '.join(emotion.get('secondary', []))}")
    print(f"   Valence: {emotion.get('valence', 0):.2f} (positive/negative)")
    print(f"   Arousal: {emotion.get('arousal', 0):.2f} (energy level)")
    print(f"   Confidence: {emotion.get('confidence', 0):.2f}\n")

    # Habits
    habits = result.get("habits", {})
    print("📊 Habits Summary:")
    for habit in habits.get("habits", []):
        status_emoji = {"positive": "✅", "negative": "❌", "neutral": "➖"}.get(habit.get("status", "neutral"), "•")
        print(f"   {status_emoji} [{habit.get('category', 'N/A')}] {habit.get('description', '')}")

    if habits.get("concerns"):
        print(f"\n   ⚠️  Concerns: {', '.join(habits.get('concerns', []))}")
    if habits.get("strengths"):
        print(f"   💪 Strengths: {', '.join(habits.get('strengths', []))}")

    print(f"\n   Summary: {habits.get('summary', 'N/A')}\n")

    # Wellness Score
    wellness_score = result.get("wellness_score", 0)
    components = result.get("wellness_components", {})

    print(f"🎯 Wellness Score: {wellness_score}/100")
    print(f"   Components:")
    print(f"     • Sentiment: {components.get('sentiment_score', 0):.1f}/30")
    print(f"     • Valence: {components.get('valence_score', 0):.1f}/25")
    print(f"     • Habits: {components.get('habit_score', 0):.1f}/25")
    print(f"     • Stress: {components.get('stress_score', 0):.1f}/20\n")

    # Advice
    advice = result.get("advice", {})
    print("💡 Personalized Advice:")
    for i, tip in enumerate(advice.get("tips", []), 1):
        print(f"\n   {i}. [{tip.get('category', 'General')}] {tip.get('action', '')}")
        if tip.get("why"):
            print(f"      → Why: {tip.get('why')}")

    print(f"\n🌟 Motivation: {advice.get('motivation', 'Keep going!')}")

    if advice.get("disclaimer"):
        print(f"\n⚕️  Note: {advice.get('disclaimer')}")

    if advice.get("resources"):
        print(f"\n📚 Resources: {', '.join(advice.get('resources', []))}")

    # Latencies
    latencies = result.get("latencies", {})
    if latencies:
        print("\n⏱️  Performance:")
        total_latency = sum(latencies.values())
        for component, latency in latencies.items():
            print(f"   • {component}: {latency:.0f}ms")
        print(f"   • Total: {total_latency:.0f}ms")

    # Errors
    errors = result.get("errors", [])
    if errors:
        print("\n⚠️  Errors:")
        for error in errors:
            print(f"   • {error}")

    print("\n" + "="*60 + "\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="AI Wellness Coach Demo")
    parser.add_argument("--audio", type=str, help="Path to audio file (skip recording)")
    parser.add_argument("--record", action="store_true", help="Record audio from microphone")
    parser.add_argument("--duration", type=int, default=10, help="Recording duration in seconds")
    parser.add_argument("--text", type=str, help="Analyze text directly (skip audio)")
    parser.add_argument("--output", type=str, help="Save results to JSON file")
    parser.add_argument("--env", type=str, help="Path to .env file")

    args = parser.parse_args()

    # Load environment
    env_path = args.env or os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        load_dotenv(env_path)
        print(f"✅ Loaded environment from {env_path}")
    else:
        print(f"⚠️  No .env file found at {env_path}")

    # Determine input method
    audio_path = None
    result: dict = {}

    if args.text:
        # Text-only mode
        print(f"📝 Analyzing text: {args.text[:100]}...")

        from src.langgraph_def.nodes import (
            WellnessState,
            emotion_detection_node,
            habit_summarization_node,
            wellness_score_node,
            advice_generation_node,
        )
        from src.ollama.client import OllamaClient

        state: WellnessState = {
            "transcript": args.text,
            "session_id": "demo-text",
            "user_id": "demo",
            "errors": [],
            "latencies": {},
        }

        ollama_client = OllamaClient()
        state = emotion_detection_node(state, ollama_client)
        state = habit_summarization_node(state, ollama_client)
        state = wellness_score_node(state)
        state = advice_generation_node(state, ollama_client)

        result = dict(state)

    elif args.audio:
        # Use provided audio file
        audio_path = args.audio
        if not os.path.exists(audio_path):
            print(f"❌ Audio file not found: {audio_path}")
            return
        print(f"🎵 Using audio file: {audio_path}")

    elif args.record:
        # Record new audio
        audio_data = record_audio(duration=args.duration)
        audio_path = save_audio_to_file(audio_data, filename="demo_recording.wav")
        print(f"💾 Saved recording to: {audio_path}")

    else:
        print("❌ Please specify --audio, --record, or --text")
        parser.print_help()
        return

    # Run workflow if we have audio
    if audio_path:
        print("🤖 Running wellness coach workflow...")
        result = run_wellness_workflow_sync(
            audio_path=audio_path,
            session_id="demo-session",
            user_id="demo-user",
        )

    # Print results
    print_results(result)

    # Save to file if requested
    if args.output:
        with open(args.output, "w") as f:
            json.dump(result, f, indent=2)
        print(f"💾 Results saved to: {args.output}")


if __name__ == "__main__":
    main()
