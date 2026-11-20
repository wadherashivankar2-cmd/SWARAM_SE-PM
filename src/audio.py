"""
SWARAM // Audio Prosody & Vocal Telemetry Module.
Extracts normalized RMS energy, vocal intensity tiers, emphasis alerts,
multimodal vocal-lexical dissonance, and acoustic pacing telemetry.
"""

import os
import re
from typing import Any, Dict, List, Optional
import librosa
import numpy as np


def extract_segment_prosody(audio_path: str, segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Extract vocal energy and prosody metrics for each transcript segment.

    Computes:
    - vocal_energy: Normalized RMS energy across the audio stream (0.0 to 1.0).
    - vocal_intensity: Discrete category ('CALM', 'MODERATE', 'HIGH_ENERGY').
    - emphasis_alert: True when high vocal energy intersects with an expressive or high-confidence tone.

    Args:
        audio_path: Path to the audio file.
        segments: List of segment dictionaries containing 'start', 'end', 'emotion', 'confidence'.

    Returns:
        The updated list of segment dictionaries with prosodic telemetry.
    """
    if not segments:
        return segments

    if not os.path.exists(audio_path):
        for seg in segments:
            seg["vocal_energy"] = 0.5
            seg["vocal_intensity"] = "MODERATE"
            seg["emphasis_alert"] = False
        return segments

    try:
        y, sr = librosa.load(audio_path, sr=16000, mono=True)
        total_samples = len(y)

        # 1. Compute raw RMS for each segment window
        raw_energies: List[float] = []
        for seg in segments:
            start_sec = float(seg.get("start", 0.0))
            end_sec = float(seg.get("end", 0.0))

            start_idx = max(0, min(total_samples, int(round(start_sec * sr))))
            end_idx = max(start_idx, min(total_samples, int(round(end_sec * sr))))
            chunk = y[start_idx:end_idx]

            if len(chunk) > 0:
                rms = float(np.sqrt(np.mean(chunk**2)))
            else:
                rms = 0.0
            raw_energies.append(rms)

        # 2. Normalize against peak segment energy (95th percentile or max)
        if raw_energies:
            valid_energies = [e for e in raw_energies if e > 0]
            if valid_energies:
                peak_ref = float(np.percentile(valid_energies, 95))
                if peak_ref <= 0:
                    peak_ref = max(valid_energies)
            else:
                peak_ref = 1.0
        else:
            peak_ref = 1.0

        if peak_ref <= 0:
            peak_ref = 1.0

        # 3. Assign metrics and emphasis alerts
        for seg, raw_e in zip(segments, raw_energies):
            norm_e = round(min(1.0, max(0.0, raw_e / peak_ref)), 3)
            seg["vocal_energy"] = norm_e

            if norm_e >= 0.70:
                intensity = "HIGH_ENERGY"
            elif norm_e <= 0.35:
                intensity = "CALM"
            else:
                intensity = "MODERATE"

            seg["vocal_intensity"] = intensity

            # Emphasis alert: high delivery energy combined with expressive sentiment
            em = str(seg.get("emotion", "neutral")).lower()
            conf = float(seg.get("confidence", 0.0))
            is_expressive = (em != "neutral") or (conf >= 0.75)
            seg["emphasis_alert"] = bool(intensity == "HIGH_ENERGY" and is_expressive)

    except Exception:
        # Graceful fallback if audio decoding fails
        for seg in segments:
            seg["vocal_energy"] = 0.5
            seg["vocal_intensity"] = "MODERATE"
            seg["emphasis_alert"] = False

    return segments


def detect_multimodal_dissonance(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Cross-reference acoustic prosody against lexical emotion to detect multimodal dissonance.

    Flags:
    - 'VOCAL_SURGE': High vocal energy/intensity intersecting with emotionally neutral words.
    - 'DEADPAN_SUBTEXT': Flat, calm acoustic delivery (<0.25 energy) contradicting high-valence words ('joy', 'surprise').
    - 'ALIGNED': Acoustic prosody and lexical sentiment are concordant.

    Args:
        segments: List of segment dictionaries with 'vocal_energy', 'vocal_intensity', 'emotion', 'confidence'.

    Returns:
        The updated list of segments with 'dissonance_type' populated.
    """
    for seg in segments:
        vocal_intensity = seg.get("vocal_intensity", "MODERATE")
        vocal_energy = float(seg.get("vocal_energy", 0.5))
        emotion = str(seg.get("emotion", "neutral")).lower()

        if vocal_intensity == "HIGH_ENERGY" and emotion == "neutral":
            dissonance = "VOCAL_SURGE"
        elif vocal_energy < 0.25 and emotion in ("joy", "surprise"):
            dissonance = "DEADPAN_SUBTEXT"
        else:
            dissonance = "ALIGNED"

        seg["dissonance_type"] = dissonance

    return segments


def compute_speech_pacing(
    segments: List[Dict[str, Any]],
    total_duration: float,
    chapters: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Compute speech pacing metrics, vocal density, and spoken filler counts.

    Calculates:
    - overall_wpm: Average Words Per Minute across active spoken duration.
    - pacing_label: "DELIBERATE" (<115 WPM), "OPTIMAL" (115–160 WPM), or "RAPID" (>160 WPM).
    - speech_density_pct: Percentage of total duration spent actively speaking vs silence/pauses.
    - filler_count: Frequency of common vocal fillers ('um', 'uh', 'like', 'you know', 'basically', 'actually').
    - per-chapter WPM attached to each chapter dict if chapters list is provided.

    Args:
        segments: List of transcript segment dictionaries.
        total_duration: Total audio stream duration in seconds.
        chapters: Optional list of chapter dictionaries to annotate with per-chapter WPM.

    Returns:
        Dictionary with pacing telemetry metrics.
    """
    if not segments:
        return {
            "overall_wpm": 0.0,
            "pacing_label": "DELIBERATE",
            "speech_density_pct": 0.0,
            "filler_count": 0,
            "total_words": 0,
            "spoken_duration_seconds": 0.0,
        }

    total_words = sum(len(str(seg.get("text", "")).strip().split()) for seg in segments)

    # 1. Merge overlapping spoken intervals to accurately calculate spoken duration
    intervals: List[List[float]] = []
    for seg in segments:
        s_start = float(seg.get("start", 0.0))
        s_end = float(seg.get("end", 0.0))
        if s_end > s_start:
            intervals.append([s_start, s_end])

    intervals.sort(key=lambda x: x[0])
    merged: List[List[float]] = []
    for interval in intervals:
        if not merged:
            merged.append(interval)
        else:
            if interval[0] <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], interval[1])
            else:
                merged.append(interval)

    spoken_duration = sum(item[1] - item[0] for item in merged)
    if total_duration > 0:
        spoken_duration = min(spoken_duration, total_duration)

    # 2. Compute overall WPM & Pacing label
    active_minutes = (spoken_duration / 60.0) if spoken_duration > 0 else (total_duration / 60.0 if total_duration > 0 else 0.0)
    if active_minutes > 0 and total_words > 0:
        overall_wpm = round(total_words / active_minutes, 1)
    else:
        overall_wpm = 0.0

    if overall_wpm < 115.0:
        pacing_label = "DELIBERATE"
    elif overall_wpm <= 160.0:
        pacing_label = "OPTIMAL"
    else:
        pacing_label = "RAPID"

    # 3. Speech density percentage
    if total_duration > 0:
        speech_density_pct = round(min(100.0, max(0.0, (spoken_duration / total_duration) * 100.0)), 1)
    else:
        speech_density_pct = 100.0 if total_words > 0 else 0.0

    # 4. Spoken filler counts
    filler_regex = re.compile(r"\b(um|uh|like|you know|basically|actually)\b", re.IGNORECASE)
    filler_count = sum(len(filler_regex.findall(str(seg.get("text", "")))) for seg in segments)

    # 5. Attach per-chapter WPM if chapters are provided
    if chapters:
        for ch in chapters:
            ch_start = float(ch.get("start", 0.0))
            ch_end = float(ch.get("end", 0.0))
            ch_dur = max(0.0, ch_end - ch_start)

            ch_segs = [s for s in segments if ch_start <= float(s.get("start", 0.0)) < ch_end]
            if ch_segs:
                ch_words = sum(len(str(s.get("text", "")).strip().split()) for s in ch_segs)
                ch_spoken_sec = sum(max(0.0, float(s.get("end", 0.0)) - float(s.get("start", 0.0))) for s in ch_segs)
            else:
                ch_words = len(str(ch.get("text", "")).strip().split())
                ch_spoken_sec = ch_dur

            eff_min = (ch_spoken_sec / 60.0) if ch_spoken_sec > 0 else (ch_dur / 60.0 if ch_dur > 0 else 0.0)
            if eff_min > 0 and ch_words > 0:
                ch_wpm = round(ch_words / eff_min, 1)
            else:
                ch_wpm = overall_wpm

            if ch_wpm < 115.0:
                ch_pacing_lbl = "DELIBERATE"
            elif ch_wpm <= 160.0:
                ch_pacing_lbl = "OPTIMAL"
            else:
                ch_pacing_lbl = "RAPID"

            ch["wpm"] = ch_wpm
            ch["pacing_label"] = ch_pacing_lbl

    return {
        "overall_wpm": overall_wpm,
        "pacing_label": pacing_label,
        "speech_density_pct": speech_density_pct,
        "filler_count": filler_count,
        "total_words": total_words,
        "spoken_duration_seconds": round(spoken_duration, 2),
    }
