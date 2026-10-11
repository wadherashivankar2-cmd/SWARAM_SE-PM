"""
Audio Transcription Module using Faster-Whisper.
"""

import os
from typing import Any, Dict, List, Optional
from faster_whisper import WhisperModel

# Configuration for model loading
MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")
DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

_model: Optional[WhisperModel] = None


def get_transcribe_model() -> WhisperModel:
    """
    Get or initialize the Faster-Whisper model singleton.

    Returns:
        The loaded WhisperModel instance.
    """
    global _model
    if _model is None:
        _model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
    return _model


# Load Faster-Whisper once at import time
model = get_transcribe_model()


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

    current_model = get_transcribe_model()
    segments, _info = current_model.transcribe(audio_path)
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
