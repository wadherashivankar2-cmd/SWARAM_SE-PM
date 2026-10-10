"""
Audio Transcription Module using Faster-Whisper.
"""

import os
from typing import Any, Dict, List
from faster_whisper import WhisperModel

# Configuration for model loading
MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")
DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

# Load Faster-Whisper once at import time
model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)


def transcribe(audio_path: str) -> List[Dict[str, Any]]:
    """
    Transcribe an audio file and return timestamped segments.

    Args:
        audio_path: Path to the audio file to transcribe.

    Returns:
        List of dictionaries containing segment details:
        [{'start': float, 'end': float, 'text': str}, ...]
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    segments, _info = model.transcribe(audio_path)
    results: List[Dict[str, Any]] = []

    for segment in segments:
        text = segment.text.strip()
        if text:
            results.append({
                "start": round(float(segment.start), 2),
                "end": round(float(segment.end), 2),
                "text": text,
            })

    return results
