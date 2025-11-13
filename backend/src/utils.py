"""
Utility functions for the AI Wellness Coach backend.
"""
import os
import json
import tempfile
import re
from typing import Dict, Any, Optional
import numpy as np
import scipy.io.wavfile


def parse_json_response(response_text: str, node_name: str = "unknown", default_response: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Parse JSON response from LLM, handling markdown code blocks and extraction.

    Args:
        response_text: Raw response text from LLM
        node_name: Name of the node for logging purposes
        default_response: Default response to return if parsing fails

    Returns:
        Parsed JSON dictionary or default response
    """
    if default_response is None:
        default_response = {}

    print(f"\n{'='*60}")
    print(f"{node_name.upper()} - Raw Ollama Response:")
    print(f"Response length: {len(response_text)} characters")
    print(f"Response text:\n{response_text}")
    print(f"{'='*60}\n")

    try:
        # Attempt to find JSON within the response text, allowing for markdown blocks
        json_match = re.search(r"```(json)?\s*(\{.*?\})\s*```", response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(2)
            print(f"DEBUG: Extracted JSON from markdown block in {node_name}")
        else:
            # Fallback to finding the first and last curly braces
            json_start = response_text.find("{")
            json_end = response_text.rfind("}") + 1
            if json_start != -1 and json_end != 0:
                json_str = response_text[json_start:json_end]
                print(f"DEBUG: Extracted JSON by finding curly braces in {node_name}")
            else:
                raise ValueError("No JSON object found in the response.")

        print(f"DEBUG ({node_name}): Extracted JSON (first 500 chars):\n{json_str[:500]}\n")

        # Parse the extracted JSON string
        parsed_data = json.loads(json_str)
        print(f"✅ Successfully parsed {node_name} JSON\n")
        return parsed_data

    except (json.JSONDecodeError, ValueError) as e:
        print(f"❌ ERROR ({node_name}): JSON parsing failed!")
        print(f"ERROR Type: {type(e).__name__}")
        print(f"ERROR Message: {str(e)}")
        print(f"ERROR Details: Response was {len(response_text)} characters")
        print(f"   Returning default response\n")
        return default_response


def save_audio_to_file(audio: np.ndarray, samplerate: int = 16000, filename: Optional[str] = None) -> str:
    """
    Save audio numpy array to WAV file.

    Args:
        audio: Audio data as numpy array
        samplerate: Sample rate in Hz
        filename: Optional filename, creates temp file if not provided

    Returns:
        Path to saved audio file
    """
    if filename is None:
        fd, filename = tempfile.mkstemp(suffix=".wav")
        os.close(fd)

    # Convert float32 to int16
    audio_int16 = (audio * 32767).astype(np.int16)
    scipy.io.wavfile.write(filename, samplerate, audio_int16)

    return filename


def cleanup_temp_file(filepath: str) -> None:
    """Remove temporary file if it exists."""
    try:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
    except Exception as e:
        print(f"Warning: Could not remove temp file {filepath}: {e}")


def normalize_audio(audio: np.ndarray) -> np.ndarray:
    """Normalize audio to range [-1, 1]."""
    max_val = np.abs(audio).max()
    if max_val > 0:
        return audio / max_val
    return audio


def validate_environment() -> Dict[str, bool]:
    """
    Validate that required environment variables and services are configured.

    Returns:
        Dictionary with validation results
    """
    results = {
        "ollama_configured": bool(os.getenv("OLLAMA_API_URL")),
        "langfuse_configured": bool(os.getenv("LANGFUSE_SECRET_KEY") and os.getenv("LANGFUSE_PUBLIC_KEY")),
        "whisper_model_set": bool(os.getenv("WHISPER_MODEL")),
    }
    return results
