"""
Audio Processing Pipeline for SWARAM.
Chains preprocessing, transcription, emotion analysis, chapter segmentation, and titling.
"""

from collections import Counter
import hashlib
import json
import os
import tempfile
import time
from typing import Any, Callable, Dict, List, Optional, Tuple
import librosa
import numpy as np
import soundfile as sf
from src.audio import (
    compute_speech_pacing,
    detect_multimodal_dissonance,
    extract_segment_prosody,
)
from src.chapters import segment_chapters
from src.emotion import detect_emotion
from src.summarizer import generate_executive_brief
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


def get_audio_metadata(audio_path: str, model_size: str = "base") -> Dict[str, Any]:
    """
    Extract technical and file metadata for an audio file.

    Args:
        audio_path: Path to the audio file.
        model_size: Model precision used for processing.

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
        "model_size": model_size,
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
    model_size: str = "base",
    stage_callback: Optional[Callable[[int, str], None]] = None,
) -> List[Dict[str, Any]]:
    """
    Preprocess, transcribe, and apply emotion classification to each segment.

    Args:
        audio_path: Path to the input audio file.
        preprocess: Whether to apply 16kHz mono resampling and silence trimming first.
        model_size: Whisper model size ('tiny', 'base', 'small').
        stage_callback: Optional callback for progress telemetry.

    Returns:
        List of segments with timestamps, text, emotion, and confidence.
    """
    from src.transcribe import transcribe

    if stage_callback:
        stage_callback(1, "[01/04] 16kHz Acoustic Normalization")

    path_to_transcribe = preprocess_audio(audio_path) if preprocess else audio_path
    try:
        if stage_callback:
            stage_callback(2, "[02/04] CTranslate2 Speech Recognition")

        segments = transcribe(path_to_transcribe, model_size=model_size)

        if stage_callback:
            stage_callback(3, "[03/04] 7-Class Affective Scoring & Vector Clustering")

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
    model_size: str = "base",
    stage_callback: Optional[Callable[[int, str], None]] = None,
) -> Dict[str, Any]:
    """
    Process audio through preprocessing, transcription, emotion detection,
    chapter segmentation, and chapter titling.

    Args:
        audio_path: Path to the input audio file.
        preprocess: Whether to resample to 16kHz mono and trim silence.
        similarity_threshold: Cosine similarity cutoff for chapter boundaries.
        generate_titles: Whether to generate descriptive titles for each chapter.
        model_size: Whisper model size ('tiny', 'base', 'small').
        stage_callback: Optional callback for progress telemetry.

    Returns:
        Dict containing 'segments' (list of enriched segment dicts) and
        'chapters' (list of titled chapter dicts).
    """
    segments = process_audio_transcription_and_emotion(
        audio_path=audio_path,
        preprocess=preprocess,
        model_size=model_size,
        stage_callback=stage_callback,
    )
    chapters = segment_chapters(
        segments=segments,
        similarity_threshold=similarity_threshold,
    )
    if generate_titles:
        if stage_callback:
            stage_callback(4, "[04/04] FLAN-T5 Chapter Synthesis")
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
    model_size: str = "base",
    stage_callback: Optional[Callable[[int, str], None]] = None,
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
        model_size: Engine precision model size ('tiny', 'base', 'small').
        stage_callback: Optional progress reporter receiving (stage_num, description).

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

    # Cache handling: incorporate model_size when non-default 'base'
    file_hash = compute_file_hash(audio_path)
    if model_size and model_size != "base":
        cache_file = os.path.join(cache_dir, f"{file_hash}_{model_size}.json")
    else:
        cache_file = os.path.join(cache_dir, f"{file_hash}.json")

    t_total_start = time.perf_counter()

    if use_cache and os.path.exists(cache_file):
        try:
            t_cache_start = time.perf_counter()
            with open(cache_file, "r", encoding="utf-8") as f:
                cached_data = json.load(f)
            retrieval_ms = round((time.perf_counter() - t_cache_start) * 1000.0, 2)

            # Ensure dissonance detection on legacy cache
            if cached_data.get("transcript") and (
                not cached_data["transcript"] or "dissonance_type" not in cached_data["transcript"][0]
            ):
                detect_multimodal_dissonance(cached_data.get("transcript", []))

            # Ensure pacing and executive brief are present if loading legacy cache
            if "pacing" not in cached_data:
                cached_data["pacing"] = compute_speech_pacing(
                    cached_data.get("transcript", []),
                    float(cached_data.get("metadata", {}).get("duration_seconds", 0.0)),
                    cached_data.get("chapters", []),
                )
            if "executive_brief" not in cached_data:
                cached_data["executive_brief"] = generate_executive_brief(
                    cached_data.get("chapters", []),
                    cached_data.get("transcript", []),
                )

            # Record telemetry for cache hit
            dur_sec = float(cached_data.get("metadata", {}).get("duration_seconds", 0.0))
            cached_tel = cached_data.get("telemetry", {})
            cached_data["telemetry"] = {
                "asr_ms": cached_tel.get("asr_ms", 0.0),
                "prosody_ms": cached_tel.get("prosody_ms", 0.0),
                "nlp_ms": cached_tel.get("nlp_ms", 0.0),
                "summary_ms": cached_tel.get("summary_ms", 0.0),
                "total_ms": retrieval_ms,
                "retrieval_ms": retrieval_ms,
                "real_time_factor": round((retrieval_ms / 1000.0) / max(dur_sec, 0.01), 3),
                "cache_status": "SHA256_CACHE_HIT",
                "architecture_stack": "INT8 CTranslate2 + FP32 DistilRoBERTa + MiniLM-L6 + FLAN-T5",
            }

            if stage_callback:
                stage_callback(4, "[04/04] Restored Neural Cognition Telemetry from Disk Cache")
            return cached_data
        except (json.JSONDecodeError, OSError):
            pass

    # Extract metadata
    metadata = get_audio_metadata(audio_path, model_size=model_size)

    # 1. ASR Transcription
    t_asr = time.perf_counter()
    if stage_callback:
        stage_callback(1, "[01/04] 16kHz Acoustic Normalization")
    path_to_transcribe = preprocess_audio(audio_path) if preprocess else audio_path
    try:
        from src.transcribe import transcribe
        if stage_callback:
            stage_callback(2, "[02/04] CTranslate2 Speech Recognition")
        raw_segments = transcribe(path_to_transcribe, model_size=model_size)
    finally:
        if preprocess and path_to_transcribe != audio_path and os.path.exists(path_to_transcribe):
            try:
                os.remove(path_to_transcribe)
            except OSError:
                pass
    asr_ms = round((time.perf_counter() - t_asr) * 1000.0, 2)

    # 2. NLP Affective Scoring & Chapter Segmentation
    t_nlp = time.perf_counter()
    if stage_callback:
        stage_callback(3, "[03/04] 7-Class Affective Scoring & Vector Clustering")
    segments = apply_emotions_to_segments(raw_segments)
    chapters = segment_chapters(
        segments=segments,
        similarity_threshold=similarity_threshold,
    )
    nlp_ms = round((time.perf_counter() - t_nlp) * 1000.0, 2)

    # 3. Multimodal Prosody, Dissonance Detection & Speech Pacing
    t_prosody = time.perf_counter()
    segments = extract_segment_prosody(audio_path, segments)
    segments = detect_multimodal_dissonance(segments)
    pacing = compute_speech_pacing(
        segments=segments,
        total_duration=float(metadata.get("duration_seconds", 0.0)),
        chapters=chapters,
    )
    prosody_ms = round((time.perf_counter() - t_prosody) * 1000.0, 2)

    # 4. FLAN-T5 Chapter Titling & Executive Brief
    t_summary = time.perf_counter()
    if generate_titles:
        if stage_callback:
            stage_callback(4, "[04/04] FLAN-T5 Chapter Synthesis")
        chapters = title_chapters(chapters)

    for ch in chapters:
        ch_emotion, ch_conf = derive_chapter_emotion(ch.get("segments", []))
        ch["emotion"] = ch_emotion
        ch["confidence"] = ch_conf

    executive_brief = generate_executive_brief(
        chapters=chapters,
        segments=segments,
    )
    summary_ms = round((time.perf_counter() - t_summary) * 1000.0, 2)

    total_ms = round((time.perf_counter() - t_total_start) * 1000.0, 2)
    duration_seconds = float(metadata.get("duration_seconds", 0.0))
    rtf = round((total_ms / 1000.0) / max(duration_seconds, 0.01), 3)

    telemetry = {
        "asr_ms": asr_ms,
        "prosody_ms": prosody_ms,
        "nlp_ms": nlp_ms,
        "summary_ms": summary_ms,
        "total_ms": total_ms,
        "real_time_factor": rtf,
        "cache_status": "COLD_INFERENCE",
        "architecture_stack": "INT8 CTranslate2 + FP32 DistilRoBERTa + MiniLM-L6 + FLAN-T5",
    }

    # Full text and overall tone summary
    full_text = " ".join(s.get("text", "").strip() for s in segments)
    tone_summary = calculate_tone_summary(segments)

    result_payload: Dict[str, Any] = {
        "metadata": metadata,
        "transcript": segments,
        "full_text": full_text,
        "chapters": chapters,
        "tone_summary": tone_summary,
        "pacing": pacing,
        "executive_brief": executive_brief,
        "telemetry": telemetry,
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


def list_cached_analyses(cache_dir: str = DEFAULT_CACHE_DIR) -> List[Dict[str, Any]]:
    """
    Scan cache_dir for valid cached JSON analysis files and return lightweight summaries.

    Returns:
        List of dicts containing session summaries sorted by most recently modified first.
    """
    if not os.path.exists(cache_dir):
        return []

    summaries: List[Dict[str, Any]] = []
    for fname in os.listdir(cache_dir):
        if not fname.endswith(".json"):
            continue
        fpath = os.path.join(cache_dir, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)

            meta = data.get("metadata", {})
            tone = data.get("tone_summary", {})
            chapters = data.get("chapters", [])
            first_title = chapters[0].get("title", "Untitled") if chapters else "Full Session"

            summaries.append({
                "audio_hash": meta.get("sha256", os.path.splitext(fname)[0]),
                "file_name": meta.get("file_name", fname),
                "cache_path": fpath,
                "dominant_tone": tone.get("dominant_emotion", "neutral"),
                "duration_seconds": float(meta.get("duration_seconds", 0.0)),
                "total_chapters": len(chapters),
                "first_chapter_title": first_title,
                "model_size": meta.get("model_size", "base"),
                "timestamp_mtime": os.path.getmtime(fpath),
            })
        except Exception:
            continue

    summaries.sort(key=lambda x: x["timestamp_mtime"], reverse=True)
    return summaries


# Pipeline orchestrator aliases
analyze_podcast = process_audio
run_pipeline = process_audio
