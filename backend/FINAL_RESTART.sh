#!/bin/bash
# FINAL FIX - Restart Backend with All Fixes Applied

echo "🔧 AI Wellness Coach - Final Fix Restart"
echo "========================================"
echo ""

cd "/Users/ramkumarjayakumar/Dev/AI Wellness Coach/backend"

echo "1️⃣  Killing all existing backend processes..."
pkill -f "uvicorn src.api.main" 2>/dev/null || echo "   No existing processes found"
sleep 2

echo ""
echo "2️⃣  Clearing ALL Python cache (including .pyc files)..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true
find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
echo "   ✅ Cache cleared"

echo ""
echo "3️⃣  Verifying .env file has correct model names..."
if grep -q "MODEL_ADVICE=deepseek-r1:7b" .env; then
    echo "   ✅ Model names are correct (deepseek-r1:7b)"
else
    echo "   ❌ WARNING: Model names may be incorrect!"
    echo "   Current MODEL settings:"
    grep "MODEL_" .env | head -3
fi

echo ""
echo "4️⃣  Activating virtual environment..."
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "   ✅ Virtual environment activated"
else
    echo "   ❌ ERROR: Virtual environment not found!"
    exit 1
fi

echo ""
echo "5️⃣  Verifying all fixes are in place..."

# Check if parse_json_response is imported in nodes.py
if grep -q "from ..utils import parse_json_response" src/langgraph_def/nodes.py; then
    echo "   ✅ nodes.py imports parse_json_response"
else
    echo "   ❌ WARNING: parse_json_response import missing!"
fi

# Check if emotion node uses parse_json_response
if grep -q "parse_json_response(response_text, \"emotion" src/langgraph_def/nodes.py; then
    echo "   ✅ emotion_detection_node uses helper function"
else
    echo "   ⚠️  emotion_detection_node may not use helper"
fi

# Check if Ollama client uses response.json()
if grep -q "data = response.json()" src/ollama/client.py; then
    echo "   ✅ Ollama client uses correct JSON parsing"
else
    echo "   ⚠️  Ollama client may use old parsing"
fi

echo ""
echo "6️⃣  Starting backend server..."
echo ""
echo "========================================"
echo "🚀 Backend starting now!"
echo "========================================"
echo ""
echo "Watch for these startup messages:"
echo "  ✅ 🔧 Loaded .env from: ..."
echo "  ✅ 🔧 LANGFUSE_SECRET_KEY: SET"
echo "  ✅ 🔍 Langfuse Initialization Debug:"
echo "  ✅ ✅ Langfuse ENABLED"
echo ""
echo "If you DON'T see these, the code hasn't reloaded!"
echo ""
echo "Press CTRL+C to stop"
echo "========================================"
echo ""

# Start the server
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

