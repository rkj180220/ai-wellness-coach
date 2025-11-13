"""
FastAPI backend for AI Wellness Coach.
Provides REST API endpoints for frontend consumption.
"""
import os
import uuid
import tempfile
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from pathlib import Path

print("="*80)
print("✅✅✅ AI WELLNESS COACH BACKEND - MAIN.PY LOADED (NOVEMBER 13, 2025) ✅✅✅")
print("="*80)

from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile, HTTPException, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn
import logging
from fastapi.requests import Request

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
print(f"🔧 Loaded .env from: {env_path}")
print(f"🔧 LANGFUSE_SECRET_KEY: {'SET' if os.getenv('LANGFUSE_SECRET_KEY') else 'NOT SET'}")

from ..langgraph_def.graph_def import run_wellness_workflow_sync
from ..utils import cleanup_temp_file  # removed unused save_audio_to_file
from ..ollama.client import OllamaClient
from ..langfuse.instrumentation import get_langfuse


# Configure logging
log_file = Path(__file__).parent.parent.parent / "debug.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# Pydantic models for request/response
class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str
    services: Dict[str, bool]


class AudioAnalysisRequest(BaseModel):
    """Request model for text-based analysis (no audio)."""
    text: str = Field(..., description="Transcript text to analyze")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")


class AudioAnalysisResponse(BaseModel):
    """Response model for wellness analysis."""
    session_id: str
    transcript: str
    emotion: Dict[str, Any]
    habits: Dict[str, Any]
    wellness_score: float
    wellness_components: Dict[str, float]
    advice: Dict[str, Any]
    latencies: Dict[str, float]
    errors: list
    timestamp: str


class FeedbackRequest(BaseModel):
    """User feedback on advice quality."""
    session_id: str
    empathy_rating: int = Field(..., ge=1, le=5, description="Empathy rating (1-5)")
    helpfulness_rating: int = Field(..., ge=1, le=5, description="Helpfulness rating (1-5)")
    actionability_rating: int = Field(..., ge=1, le=5, description="Actionability rating (1-5)")
    comments: Optional[str] = Field(None, description="Additional comments")


class ModelsResponse(BaseModel):
    """Available Ollama models."""
    models: list


# Initialize FastAPI app
app = FastAPI(
    title="AI Wellness Coach API",
    description="Backend API for voice-first wellness coaching with LangGraph + Ollama + Whisper",
    version="1.0.0",
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add a middleware to log all requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request path: {request.url.path}")
    response = await call_next(request)
    return response


# ==============================
# API Endpoints
# ==============================

@app.get("/", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint."""
    ollama = OllamaClient()

    # Check Ollama availability
    ollama_available = False
    try:
        models = ollama.list_models()
        ollama_available = len(models) > 0
    except Exception:
        pass

    # Check Langfuse
    langfuse_configured = bool(os.getenv("LANGFUSE_SECRET_KEY") and os.getenv("LANGFUSE_PUBLIC_KEY"))
    langfuse_instance = get_langfuse()
    langfuse_available = langfuse_configured and langfuse_instance.enabled

    return HealthCheckResponse(
        status="healthy",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version="1.0.0",
        services={
            "ollama": ollama_available,
            "langfuse": langfuse_available,  # True only if configured AND connected
            "whisper": True,  # Always available if backend is running
        }
    )


@app.post("/api/v1/analyze/audio", response_model=AudioAnalysisResponse)
async def analyze_audio(
    background_tasks: BackgroundTasks,
    audio_file: UploadFile = File(..., description="Audio file (WAV, MP3, etc.)"),
    user_id: Optional[str] = Form(None),
    session_id: Optional[str] = Form(None),
):
    """
    Analyze audio file and return wellness insights.

    This endpoint:
    1. Accepts audio file upload
    2. Runs the complete LangGraph workflow
    3. Returns emotion, habits, wellness score, and advice
    """
    temp_audio_path = None

    try:
        # Generate session ID if not provided
        if not session_id:
            session_id = str(uuid.uuid4())

        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            content = await audio_file.read()
            tmp.write(content)
            temp_audio_path = tmp.name

        # Run workflow
        result = run_wellness_workflow_sync(
            audio_path=temp_audio_path,
            session_id=session_id,
            user_id=user_id or "anonymous",
        )

        # Clean up temp file in background
        background_tasks.add_task(cleanup_temp_file, temp_audio_path)

        # Format response
        return AudioAnalysisResponse(
            session_id=result.get("session_id", session_id),
            transcript=result.get("transcript", ""),
            emotion=result.get("emotion", {}),
            habits=result.get("habits", {}),
            wellness_score=result.get("wellness_score", 50.0),
            wellness_components=result.get("wellness_components", {}),
            advice=result.get("advice", {}),
            latencies=result.get("latencies", {}),
            errors=result.get("errors", []),
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    except Exception as e:
        if temp_audio_path:
            cleanup_temp_file(temp_audio_path)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/api/v1/analyze/text", response_model=AudioAnalysisResponse)
async def analyze_text(request: AudioAnalysisRequest):
    """
    Analyze text directly (skip transcription).
    Useful for testing or when transcript is already available.
    """
    logger.info(f"Received request for /api/v1/analyze/text with text: '{request.text}'")
    try:
        session_id = request.session_id or str(uuid.uuid4())
        logger.info(f"Session ID: {session_id}")

        # Run the workflow, skipping the transcription node
        result = run_wellness_workflow_sync(
            transcript=request.text,
            session_id=session_id,
            user_id=request.user_id or "anonymous",
        )
        logger.info(f"Workflow result: {result}")

        return AudioAnalysisResponse(
            session_id=result.get("session_id", session_id),
            transcript=result.get("transcript", ""),
            emotion=result.get("emotion", {}),
            habits=result.get("habits", {}),
            wellness_score=result.get("wellness_score", 50.0),
            wellness_components=result.get("wellness_components", {}),
            advice=result.get("advice", {}),
            latencies=result.get("latencies", {}),
            errors=result.get("errors", []),
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/api/v1/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit user feedback on advice quality.

    This data can be used for model evaluation and improvement.
    """
    try:
        # Log to Langfuse
        langfuse = get_langfuse()
        langfuse.trace_event(
            name="user_feedback",
            input_data={"session_id": feedback.session_id},
            output_data={
                "empathy": feedback.empathy_rating,
                "helpfulness": feedback.helpfulness_rating,
                "actionability": feedback.actionability_rating,
                "comments": feedback.comments,
            },
            session_id=feedback.session_id,
            tags=["feedback", "evaluation"],
        )

        return JSONResponse(
            content={
                "status": "success",
                "message": "Feedback received",
                "session_id": feedback.session_id,
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit feedback: {str(e)}")


@app.get("/api/v1/models", response_model=ModelsResponse)
async def list_models():
    """List available Ollama models."""
    try:
        ollama = OllamaClient()
        models = ollama.list_models()

        return ModelsResponse(
            models=[m.get("name", "") for m in models if "name" in m]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")


@app.post("/api/v1/models/pull/{model_name}")
async def pull_model(model_name: str):
    """
    Pull/download an Ollama model.

    This is a long-running operation.
    """
    try:
        ollama = OllamaClient()
        success = ollama.pull_model(model_name)

        if success:
            return JSONResponse(content={"status": "success", "model": model_name})
        else:
            raise HTTPException(status_code=500, detail="Failed to pull model")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to pull model: {str(e)}")


@app.get("/api/v1/config")
async def get_config():
    """Get current configuration (non-sensitive)."""
    return JSONResponse(
        content={
            "ollama_url": os.getenv("OLLAMA_API_URL", "http://localhost:11434"),
            "models": {
                "advice": os.getenv("MODEL_ADVICE", "llama3"),
                "emotion": os.getenv("MODEL_EMOTION", "llama3"),
                "summarizer": os.getenv("MODEL_SUMMARIZER", "llama3"),
            },
            "whisper": {
                "model": os.getenv("WHISPER_MODEL", "base"),
                "device": os.getenv("WHISPER_DEVICE", "cpu"),
            },
            "langfuse_enabled": bool(os.getenv("LANGFUSE_SECRET_KEY") and os.getenv("LANGFUSE_PUBLIC_KEY")),
            "langfuse_base_url": os.getenv("LANGFUSE_BASE_URL", "http://localhost:3000"),
        }
    )


@app.get("/api/v1/langfuse/status")
async def langfuse_status():
    """Return Langfuse integration status for diagnostics."""
    lf = get_langfuse()
    return lf.get_status()


@app.post("/api/v1/langfuse/test")
async def langfuse_test(label: str = "diagnostic"):
    """Send a test trace to Langfuse and return result."""
    lf = get_langfuse()
    return lf.send_test_trace(label=label)


@app.get("/api/v1/langfuse/ping")
async def langfuse_ping():
    """Ping Langfuse server to verify reachability."""
    lf = get_langfuse()
    return lf.ping_server()


# ==============================
# Main
# ==============================

def start_server(host: str = None, port: int = None, reload: bool = False):
    """Start the FastAPI server."""
    host = host or os.getenv("API_HOST", "0.0.0.0")
    port = port or int(os.getenv("API_PORT", "8000"))

    uvicorn.run(
        "src.api.main:app",
        host=host,
        port=port,
        reload=reload,
    )


if __name__ == "__main__":
    start_server(reload=True)
