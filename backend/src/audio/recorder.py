"""
Audio recording utility for capturing voice check-ins.
"""
import numpy as np
import sounddevice as sd
from typing import Optional, Tuple


class AudioRecorder:
    """Simple audio recorder for wellness check-ins."""

    def __init__(self, samplerate: int = 16000, channels: int = 1):
        """
        Initialize audio recorder.

        Args:
            samplerate: Sample rate in Hz
            channels: Number of audio channels (1 for mono)
        """
        self.samplerate = samplerate
        self.channels = channels

    def record(self, duration: int) -> np.ndarray:
        """
        Record audio from default microphone.

        Args:
            duration: Recording duration in seconds

        Returns:
            Audio data as numpy array
        """
        print(f"🎙️  Recording for {duration} seconds...")

        audio = sd.rec(
            int(duration * self.samplerate),
            samplerate=self.samplerate,
            channels=self.channels,
            dtype='float32'
        )
        sd.wait()

        print("✅ Recording complete")

        # Squeeze to remove channel dimension if mono
        if self.channels == 1:
            audio = np.squeeze(audio)

        return audio

    def list_devices(self) -> list:
        """List available audio devices."""
        return sd.query_devices()

    def get_default_device(self) -> dict:
        """Get default input device."""
        return sd.query_devices(kind='input')


def record_audio_simple(duration: int = 10, samplerate: int = 16000) -> Tuple[np.ndarray, int]:
    """
    Simple function to record audio.

    Args:
        duration: Duration in seconds
        samplerate: Sample rate in Hz

    Returns:
        Tuple of (audio_data, samplerate)
    """
    recorder = AudioRecorder(samplerate=samplerate)
    audio = recorder.record(duration)
    return audio, samplerate

