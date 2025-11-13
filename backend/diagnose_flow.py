#!/usr/bin/env python3
"""
Diagnostic script to test the complete flow and identify where it's failing.
"""

import sys
import os

# Add backend to path
sys.path.insert(0, '/Users/ramkumarjayakumar/Dev/AI Wellness Coach/backend')

print("🔍 AI Wellness Coach - Complete Diagnostic")
print("=" * 70)
print()

# Step 1: Test Ollama Client
print("STEP 1: Testing Ollama Client")
print("-" * 70)

from src.ollama.client import OllamaClient

client = OllamaClient()
print(f"✅ OllamaClient imported")
print(f"   Base URL: {client.base_url}")

# Test a simple generation
print("\n📤 Testing Ollama generation...")
response = client.generate(
    model="llama3:8b",
    prompt='Return this JSON: {"test": "hello"}',
    format="json",
    temperature=0.1,
    max_tokens=50
)

print(f"\n📥 Response received:")
print(f"   - Has 'text' key: {'text' in response}")
print(f"   - Has 'error' key: {'error' in response}")
print(f"   - Text length: {len(response.get('text', ''))} chars")
print(f"   - Error: {response.get('error', 'None')}")
print(f"   - Done: {response.get('done', False)}")
print(f"   - Text content: {response.get('text', '')[:200]}")

# Step 2: Test parse_json_response
print("\n" + "=" * 70)
print("STEP 2: Testing parse_json_response Helper")
print("-" * 70)

from src.utils import parse_json_response

test_json = '{"emotion": "happy", "valence": 0.8}'
print(f"\n📤 Test input: {test_json}")

result = parse_json_response(test_json, "test", {"emotion": "unknown"})
print(f"\n📥 Result: {result}")
print(f"   - Type: {type(result)}")
print(f"   - Emotion: {result.get('emotion', 'NOT FOUND')}")

# Step 3: Test with actual Ollama response
print("\n" + "=" * 70)
print("STEP 3: Testing Complete Emotion Detection Flow")
print("-" * 70)

from src.prompts.templates import get_prompt, get_system_message

test_transcript = "I feel tired and unmotivated today"
prompt = get_prompt("emotion_v1", transcript=test_transcript)

print(f"\n📝 Test transcript: {test_transcript}")
print(f"\n📤 Calling Ollama for emotion detection...")

response = client.generate(
    model="llama3:8b",
    prompt=prompt,
    system=get_system_message("wellness"),
    temperature=0.3,
    max_tokens=300,
    format="json"
)

print(f"\n📥 Ollama Response:")
print(f"   - Error: {response.get('error', 'None')}")
print(f"   - Text length: {len(response.get('text', ''))} chars")
print(f"   - Response text:")
print(f"     {response.get('text', 'EMPTY')}")

# Parse it
print(f"\n🔄 Parsing response...")
default_emotion = {
    "emotion": "neutral",
    "valence": 0.0,
    "arousal": 0.5
}

parsed = parse_json_response(
    response.get('text', '{}'),
    "emotion_test",
    default_emotion
)

print(f"\n✅ Parsed result:")
print(f"   {parsed}")

# Step 4: Test a full node execution
print("\n" + "=" * 70)
print("STEP 4: Testing Emotion Detection Node")
print("-" * 70)

from src.langgraph_def.nodes import emotion_detection_node

test_state = {
    "transcript": "I feel tired and unmotivated today",
    "session_id": "test-session-123"
}

print(f"\n📤 Input state: {test_state}")
print(f"\n🔄 Calling emotion_detection_node...")

result_state = emotion_detection_node(test_state)

print(f"\n📥 Result state:")
print(f"   - Emotion: {result_state.get('emotion', 'NOT SET')}")
print(f"   - Errors: {result_state.get('errors', [])}")
print(f"   - Latencies: {result_state.get('latencies', {})}")

if result_state.get('errors'):
    print(f"\n❌ ERRORS FOUND:")
    for err in result_state['errors']:
        print(f"   - {err}")
else:
    print(f"\n✅ NO ERRORS - Node executed successfully!")

print("\n" + "=" * 70)
print("DIAGNOSTIC COMPLETE")
print("=" * 70)

