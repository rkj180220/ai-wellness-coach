"""
Speech-to-Text module using Faster Whisper.
"""
import os
from typing import Optional, Dict, Any
from faster_whisper import WhisperModel


class FasterWhisperSTT:
    """Faster Whisper implementation for better performance."""

    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8"):
        """
        Initialize Faster Whisper model.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
            device: Device to run on (cpu, cuda)
            compute_type: Computation type (int8, float16, float32)
        """
        self.model_size = model_size
        self.device = device
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio file to text.

        Args:
            audio_path: Path to audio file

        Returns:
            Dictionary with transcript and metadata
        """
        segments, info = self.model.transcribe(audio_path)

        # Collect all segments
        all_segments = list(segments)
        text = " ".join([seg.text for seg in all_segments])

        return {
            "text": text.strip(),
            "language": info.language,
            "segments": [
                {
                    "start": seg.start,
                    "end": seg.end,
                    "text": seg.text,
                }
                for seg in all_segments
            ],
        }


def get_whisper_transcriber(model_size: str = None, device: str = None):
    """
    Factory function to get Whisper transcriber.

    Args:
        model_size: Model size override
        device: Device override

    Returns:
        FasterWhisperSTT instance
    """
    model_size = model_size or os.getenv("WHISPER_MODEL", "base")
    device = device or os.getenv("WHISPER_DEVICE", "cpu")

    return FasterWhisperSTT(model_size=model_size, device=device)

