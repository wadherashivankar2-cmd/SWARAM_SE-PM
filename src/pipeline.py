"""
Audio Processing Pipeline for SWARAM.
"""

import os
import tempfile
from typing import Any, Dict, List, Optional, Tuple
import librosa
import numpy as np
import soundfile as sf
from src.chapters import segment_chapters
from src.emotion import detect_emotion
from src.titling import title_chapters


def load_and_preprocess_audio(
    audio_path: str,
    target_sr: int = 16000,
) -> Tuple[np.ndarray, int]:
    """
    Load an audio file, resample to target_sr (default 16kHz) mono, and trim silence.

    Args:
        audio_path: Path to the input audio file.
        target_sr: Target sampling rate in Hz (default: 16000).

    Returns:
        A tuple of (trimmed_audio_signal, sample_rate).
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Load audio: resamples to target_sr and converts to mono automatically
    y, sr = librosa.load(audio_path, sr=target_sr, mono=True)

    # Trim leading and trailing silence
    trimmed_y, _ = librosa.effects.trim(y)

    return trimmed_y, sr


def preprocess_audio(
    audio_path: str,
    output_path: Optional[str] = None,
    target_sr: int = 16000,
) -> str:
    """
    Preprocess an audio file by resampling to 16kHz mono and trimming silence.
    Saves the preprocessed audio to a WAV file.

    Args:
        audio_path: Path to the input audio file.
        output_path: Optional output path. If None, writes to a temporary WAV file.
        target_sr: Target sampling rate in Hz (default: 16000).

    Returns:
        Path to the saved preprocessed WAV file.
    """
    trimmed_y, sr = load_and_preprocess_audio(audio_path, target_sr=target_sr)

    if output_path is None:
        temp_dir = tempfile.gettempdir()
        base_name = os.path.splitext(os.path.basename(audio_path))[0]
        output_path = os.path.join(temp_dir, f"{base_name}_preprocessed_16k.wav")

    sf.write(output_path, trimmed_y, sr)
    return output_path


def apply_emotions_to_segments(
    segments: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Apply emotion detection to each transcript segment.

    Args:
        segments: List of segment dictionaries containing a 'text' field.

    Returns:
        The updated list of segment dictionaries with 'emotion' and 'confidence' fields.
    """
    for segment in segments:
        label, score = detect_emotion(segment.get("text", ""))
        segment["emotion"] = label
        segment["confidence"] = score
    return segments


def process_audio_transcription_and_emotion(
    audio_path: str,
    preprocess: bool = True,
) -> List[Dict[str, Any]]:
    """
    Preprocess, transcribe, and apply emotion classification to each segment.

    Args:
        audio_path: Path to the input audio file.
        preprocess: Whether to apply 16kHz mono resampling and silence trimming first.

    Returns:
        List of segments with timestamps, text, emotion, and confidence.
    """
    from src.transcribe import transcribe

    path_to_transcribe = preprocess_audio(audio_path) if preprocess else audio_path
    try:
        segments = transcribe(path_to_transcribe)
        return apply_emotions_to_segments(segments)
    finally:
        if preprocess and path_to_transcribe != audio_path and os.path.exists(path_to_transcribe):
            try:
                os.remove(path_to_transcribe)
            except OSError:
                pass


def process_audio_chapters(
    audio_path: str,
    preprocess: bool = True,
    similarity_threshold: float = 0.5,
    generate_titles: bool = True,
) -> Dict[str, Any]:
    """
    Process audio through preprocessing, transcription, emotion detection,
    chapter segmentation, and chapter titling.

    Args:
        audio_path: Path to the input audio file.
        preprocess: Whether to resample to 16kHz mono and trim silence.
        similarity_threshold: Cosine similarity cutoff for chapter boundaries.
        generate_titles: Whether to generate descriptive titles for each chapter.

    Returns:
        Dict containing 'segments' (list of enriched segment dicts) and
        'chapters' (list of titled chapter dicts).
    """
    segments = process_audio_transcription_and_emotion(
        audio_path=audio_path,
        preprocess=preprocess,
    )
    chapters = segment_chapters(
        segments=segments,
        similarity_threshold=similarity_threshold,
    )
    if generate_titles:
        chapters = title_chapters(chapters)

    return {
        "segments": segments,
        "chapters": chapters,
    }
