"""
Audio Processing Pipeline for SWARAM.
"""

import os
import tempfile
from typing import Optional, Tuple
import librosa
import numpy as np
import soundfile as sf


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
