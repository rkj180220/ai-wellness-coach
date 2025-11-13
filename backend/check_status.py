#!/usr/bin/env python3
"""
Quick status check for AI Wellness Coach backend.
"""
import os
import sys

print("🔍 AI Wellness Coach - Backend Status Check")
print("=" * 60)

# 1. Check Python packages
print("\n📦 Core Packages:")
packages_ok = True
try:
    from faster_whisper import WhisperModel
    print("  ✅ faster-whisper")
except ImportError:
    print("  ❌ faster-whisper")
    packages_ok = False

try:
    from langfuse import Langfuse
    print("  ✅ langfuse")
except ImportError:
    print("  ❌ langfuse")
    packages_ok = False

try:
    from langgraph.graph.state import StateGraph
    from langgraph.constants import END
    print("  ✅ langgraph_def")
except ImportError:
    print("  ❌ langgraph_def")
    packages_ok = False

try:
    from fastapi import FastAPI
    print("  ✅ fastapi")
except ImportError:
    print("  ❌ fastapi")
    packages_ok = False

# 2. Check Ollama
print("\n🤖 Ollama Status:")
import requests
try:
    response = requests.get("http://localhost:11434/api/tags", timeout=2)
    if response.status_code == 200:
        models = response.json().get("models", [])
        print(f"  ✅ Ollama running ({len(models)} models)")
        if models:
            print(f"     Models: {', '.join([m['name'] for m in models[:3]])}")
    else:
        print(f"  ⚠️  Ollama responded with status {response.status_code}")
except Exception as e:
    print(f"  ❌ Ollama not running: {e}")
    print(f"     Start with: ollama serve")

# 3. Check Langfuse
print("\n📊 Langfuse Status:")
langfuse_url = os.getenv("LANGFUSE_BASE_URL", "http://localhost:3000")
try:
    response = requests.get(langfuse_url, timeout=2)
    print(f"  ✅ Langfuse accessible at {langfuse_url}")
except Exception as e:
    print(f"  ⚠️  Langfuse not accessible at {langfuse_url}")
    print(f"     This is optional for demo")

# 4. Check .env
print("\n⚙️  Configuration:")
from dotenv import load_dotenv
load_dotenv()

if os.path.exists(".env"):
    print("  ✅ .env file found")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    if secret_key and public_key:
        print(f"  ✅ Langfuse keys configured")
    else:
        print(f"  ⚠️  Langfuse keys not set (optional)")
else:
    print("  ⚠️  .env file not found")

# Summary
print("\n" + "=" * 60)
if packages_ok:
    print("✅ Backend is ready!")
    print("\n🚀 Quick Start:")
    print("   1. Run demo: python run_demo.py --text 'I feel great!'")
    print("   2. Start API: python -m uvicorn src.api.main:app --reload")
    print("   3. API docs: http://localhost:8000/docs")
    print("\n💡 Tips:")
    print("   - Check loaded models: ollama ps")
    print("   - List all models: ollama list")
else:
    print("❌ Some packages are missing")
    print("   Run: pip install -r requirements.txt")

print()

