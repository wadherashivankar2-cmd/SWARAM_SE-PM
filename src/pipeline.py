"""
Audio Processing Pipeline for SWARAM.
Chains preprocessing, transcription, emotion analysis, chapter segmentation, and titling.
"""

from collections import Counter
import hashlib
import json
import os
import tempfile
from typing import Any, Dict, List, Optional, Tuple
import librosa
import numpy as np
import soundfile as sf
from src.chapters import segment_chapters
from src.emotion import detect_emotion
from src.titling import title_chapters

SUPPORTED_AUDIO_EXTENSIONS = {
    ".wav",
    ".mp3",
    ".m4a",
    ".ogg",
    ".flac",
    ".aac",
    ".wma",
}
DEFAULT_CACHE_DIR = os.path.join("data", "cache")


def compute_file_hash(file_path: str) -> str:
    """
    Compute the SHA-256 hash of a file for caching.

    Args:
        file_path: Path to the target file.

    Returns:
        Hexadecimal SHA-256 digest string.
    """
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
    return sha256.hexdigest()


def get_audio_metadata(audio_path: str) -> Dict[str, Any]:
    """
    Extract technical and file metadata for an audio file.

    Args:
        audio_path: Path to the audio file.

    Returns:
        Dictionary containing metadata attributes.
    """
    file_stat = os.stat(audio_path)
    file_size = file_stat.st_size

    try:
        sf_info = sf.info(audio_path)
        duration = round(float(sf_info.duration), 2)
        sample_rate = int(sf_info.samplerate)
        channels = int(sf_info.channels)
        file_format = str(sf_info.format)
    except Exception:
        # Fallback using librosa
        duration = round(float(librosa.get_duration(path=audio_path)), 2)
        sample_rate = 16000
        channels = 1
        file_format = os.path.splitext(audio_path)[1].lstrip(".").upper()

    return {
        "file_name": os.path.basename(audio_path),
        "file_path": os.path.abspath(audio_path),
        "file_size_bytes": file_size,
        "duration_seconds": duration,
        "sample_rate": sample_rate,
        "channels": channels,
        "format": file_format,
        "sha256": compute_file_hash(audio_path),
    }


def calculate_tone_summary(segments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calculate aggregate tone/sentiment statistics across transcript segments.

    Args:
        segments: List of segment dictionaries containing 'emotion' and 'confidence'.

    Returns:
        Dictionary with dominant emotion, distribution counts, percentages, and average confidence.
    """
    if not segments:
        return {
            "dominant_emotion": "neutral",
            "emotion_distribution": {},
            "emotion_percentages": {},
            "average_confidence": 0.0,
        }

    emotion_counts: Counter = Counter()
    total_conf = 0.0

    for seg in segments:
        emotion = seg.get("emotion", "neutral")
        confidence = float(seg.get("confidence", 0.0))
        emotion_counts[emotion] += 1
        total_conf += confidence

    total_segments = len(segments)
    dominant_emotion = emotion_counts.most_common(1)[0][0]
    avg_conf = round(total_conf / total_segments, 4)

    percentages = {
        emotion: round((count / total_segments) * 100, 2)
        for emotion, count in emotion_counts.items()
    }

    return {
        "dominant_emotion": dominant_emotion,
        "emotion_distribution": dict(emotion_counts),
        "emotion_percentages": percentages,
        "average_confidence": avg_conf,
    }


def derive_chapter_emotion(chapter_segments: List[Dict[str, Any]]) -> Tuple[str, float]:
    """
    Determine the dominant emotion and average confidence for a chapter.

    Args:
        chapter_segments: List of segments belonging to the chapter.

    Returns:
        Tuple of (dominant_emotion, confidence).
    """
    if not chapter_segments:
        return "neutral", 0.0

    emotion_weights: Dict[str, float] = {}
    for seg in chapter_segments:
        em = seg.get("emotion", "neutral")
        conf = float(seg.get("confidence", 0.5))
        emotion_weights[em] = emotion_weights.get(em, 0.0) + conf

    dominant = max(emotion_weights.items(), key=lambda x: x[1])[0]
    avg_conf = round(emotion_weights[dominant] / len(chapter_segments), 4)
    return dominant, avg_conf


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


def process_audio(
    audio_path: str,
    preprocess: bool = True,
    similarity_threshold: float = 0.5,
    generate_titles: bool = True,
    use_cache: bool = True,
    cache_dir: str = DEFAULT_CACHE_DIR,
) -> Dict[str, Any]:
    """
    End-to-end podcast audio processing pipeline.
    Chains: Preprocessing -> Transcription -> Emotion Detection -> Chapter Segmentation -> Titling.

    Args:
        audio_path: Path to the input audio file.
        preprocess: Whether to resample to 16kHz mono and trim silence.
        similarity_threshold: Cosine similarity threshold for chapter segmentation.
        generate_titles: Whether to generate descriptive titles for chapters.
        use_cache: Whether to use disk caching in cache_dir.
        cache_dir: Directory where cached JSON outputs are stored.

    Returns:
        Structured dictionary payload containing:
        - 'metadata': File and technical audio metadata.
        - 'transcript': List of segment dicts with timestamps, text, emotion, confidence.
        - 'full_text': Complete transcript string.
        - 'chapters': List of chapter dicts with start, end, title, emotion, confidence, text, segments.
        - 'tone_summary': Aggregate sentiment and emotional analysis.
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    ext = os.path.splitext(audio_path)[1].lower()
    if ext not in SUPPORTED_AUDIO_EXTENSIONS:
        raise ValueError(
            f"Unsupported audio format '{ext}'. Supported formats: {sorted(list(SUPPORTED_AUDIO_EXTENSIONS))}"
        )

    # Cache handling
    file_hash = compute_file_hash(audio_path)
    cache_file = os.path.join(cache_dir, f"{file_hash}.json")

    if use_cache and os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                cached_data = json.load(f)
            return cached_data
        except (json.JSONDecodeError, OSError):
            pass

    # Extract metadata
    metadata = get_audio_metadata(audio_path)

    # Run processing: transcription + emotion detection
    segments = process_audio_transcription_and_emotion(
        audio_path=audio_path,
        preprocess=preprocess,
    )

    # Segment into chapters
    chapters = segment_chapters(
        segments=segments,
        similarity_threshold=similarity_threshold,
    )

    # Title chapters if requested
    if generate_titles:
        chapters = title_chapters(chapters)

    # Enrich chapters with chapter-level emotion
    for ch in chapters:
        ch_emotion, ch_conf = derive_chapter_emotion(ch.get("segments", []))
        ch["emotion"] = ch_emotion
        ch["confidence"] = ch_conf

    # Full text and overall tone summary
    full_text = " ".join(s.get("text", "").strip() for s in segments)
    tone_summary = calculate_tone_summary(segments)

    result_payload: Dict[str, Any] = {
        "metadata": metadata,
        "transcript": segments,
        "full_text": full_text,
        "chapters": chapters,
        "tone_summary": tone_summary,
    }

    # Save to cache
    if use_cache:
        try:
            os.makedirs(cache_dir, exist_ok=True)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(result_payload, f, indent=2)
        except OSError:
            pass

    return result_payload


# Pipeline orchestrator aliases
analyze_podcast = process_audio
run_pipeline = process_audio
