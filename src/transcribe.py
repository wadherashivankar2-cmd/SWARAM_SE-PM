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

_models: Dict[str, WhisperModel] = {}


def get_transcribe_model(model_size: Optional[str] = None) -> WhisperModel:
    """
    Get or initialize the Faster-Whisper model for the specified model_size.
    Caches loaded model instances in memory by model size.

    Args:
        model_size: Model size string (e.g. 'tiny', 'base', 'small'). Defaults to WHISPER_MODEL_SIZE ('base').

    Returns:
        The loaded WhisperModel instance.
    """
    size = model_size or MODEL_SIZE
    if size not in _models:
        _models[size] = WhisperModel(size, device=DEVICE, compute_type=COMPUTE_TYPE)
    return _models[size]


# Load Faster-Whisper base model once at import time
model = get_transcribe_model()


def transcribe(audio_path: str, model_size: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Transcribe an audio file and return timestamped segments.

    Args:
        audio_path: Path to the audio file to transcribe.
        model_size: Optional Whisper model size ('tiny', 'base', 'small').

    Returns:
        List of dictionaries containing segment details:
        [{'start': float, 'end': float, 'text': str}, ...]
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    current_model = get_transcribe_model(model_size)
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
