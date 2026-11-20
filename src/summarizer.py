"""
SWARAM // Executive Brief & Standout Pull-Quote Synthesis Module.
Uses cached FLAN-T5 Seq2Seq model to synthesize 3-point executive takeaways
and selects top affective pull-quotes for creator highlights.
"""

from typing import Any, Dict, List, Optional
from src.titling import get_titling_model


def generate_executive_brief(
    chapters: List[Dict[str, Any]],
    segments: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Synthesize a 3-point executive summary and extract standout timestamped pull-quotes.

    Args:
        chapters: List of chapter dictionaries containing 'title' and 'text'.
        segments: List of segment dictionaries containing 'start', 'end', 'text',
                  'emotion', 'confidence', 'vocal_energy', 'vocal_intensity'.

    Returns:
        Dict containing:
        - 'summary_bullets': List of 3 concise executive takeaway points.
        - 'pull_quotes': List of 2-3 standout quotes with timestamps and affective tags.
    """
    summary_bullets: List[str] = []

    # -------------------------------------------------------------------------
    # 1. 3-Point Executive Takeaway Synthesis via FLAN-T5
    # -------------------------------------------------------------------------
    if not chapters and not segments:
        summary_bullets = [
            "Audio stream indexed with baseline acoustic parameters.",
            "Awaiting continuous spoken narration for semantic chapter division.",
            "Session cataloged for telemetry and speech dynamics inspection.",
        ]
    else:
        # Build concise contextual prompt from chapters
        ch_summaries: List[str] = []
        for ch in chapters:
            title = str(ch.get("title", "")).strip()
            text = str(ch.get("text", "")).strip()
            first_sent = text.split(".")[0].strip() if text else ""
            if title and first_sent and title.lower() != first_sent.lower():
                ch_summaries.append(f"{title}: {first_sent}")
            elif title:
                ch_summaries.append(title)

        if not ch_summaries and segments:
            # Fallback to first few segments if no chapters
            ch_summaries = [s.get("text", "").strip() for s in segments[:4] if s.get("text")]

        context_str = " | ".join(ch_summaries[:6])

        try:
            tok, mdl = get_titling_model()
            prompt = f"Summarize key takeaways in 3 concise bullet points: {context_str}"
            inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=512)
            outputs = mdl.generate(
                **inputs,
                max_new_tokens=90,
                num_beams=2,
                early_stopping=True,
            )
            raw_summary = tok.decode(outputs[0], skip_special_tokens=True).strip()

            candidates: List[str] = []
            for line in raw_summary.split("\n"):
                cleaned = line.strip(" -*•0123456789.)").strip()
                if len(cleaned) > 10 and cleaned not in candidates:
                    candidates.append(cleaned)

            if len(candidates) < 3:
                for part in raw_summary.replace(";", ".").split("."):
                    cleaned = part.strip(" -*•0123456789.)").strip()
                    if len(cleaned) > 12 and cleaned not in candidates:
                        candidates.append(cleaned)

            # Supplement from chapters to ensure 3 distinct points
            for ch in chapters:
                if len(candidates) >= 3:
                    break
                t = str(ch.get("title", "")).strip()
                txt = str(ch.get("text", "")).strip()
                first_sent = txt.split(".")[0].strip() if txt else ""
                bullet = f"{t} — {first_sent}" if first_sent and len(first_sent) > 15 else t
                if bullet and bullet not in candidates:
                    candidates.append(bullet)

            # High-signal editorial defaults if still fewer than 3
            editorial_fallbacks = [
                "Strategic semantic transitions identified across discourse phases.",
                "High vocal emphasis points correlate with key domain arguments.",
                "Acoustic delivery maintains coherent conversational momentum.",
            ]
            for fb in editorial_fallbacks:
                if len(candidates) >= 3:
                    break
                if fb not in candidates:
                    candidates.append(fb)

            summary_bullets = candidates[:3]
        except Exception:
            # Graceful rule-based extraction fallback
            summary_bullets = []
            for ch in chapters[:3]:
                t = ch.get("title", "Chapter")
                txt = ch.get("text", "").split(".")[0].strip()
                summary_bullets.append(f"{t}: {txt}" if txt else t)
            while len(summary_bullets) < 3:
                summary_bullets.append("Continuous narrative stream indexed for playback.")

    # -------------------------------------------------------------------------
    # 2. Standout Pull-Quote Highlights Selection
    # -------------------------------------------------------------------------
    scored_candidates: List[Dict[str, Any]] = []

    for seg in segments:
        text = str(seg.get("text", "")).strip()
        words = text.split()
        if len(words) < 3 or len(text) < 12:
            continue

        vocal_e = float(seg.get("vocal_energy", 0.5))
        conf = float(seg.get("confidence", 0.5))
        emotion = str(seg.get("emotion", "neutral")).lower()
        is_expressive = 1.0 if emotion != "neutral" else 0.0
        has_emphasis = 1.0 if seg.get("emphasis_alert") else 0.0

        # Preference for high vocal energy + emotional salience
        score = (vocal_e * 0.40) + (conf * 0.25) + (is_expressive * 0.25) + (has_emphasis * 0.35)

        scored_candidates.append({
            "start": round(float(seg.get("start", 0.0)), 2),
            "end": round(float(seg.get("end", 0.0)), 2),
            "text": text,
            "emotion": seg.get("emotion", "neutral"),
            "confidence": round(conf, 3),
            "vocal_energy": round(vocal_e, 3),
            "vocal_intensity": seg.get("vocal_intensity", "MODERATE"),
            "emphasis_alert": bool(seg.get("emphasis_alert", False)),
            "score": score,
        })

    scored_candidates.sort(key=lambda x: x["score"], reverse=True)

    # Pick top 2-3 quotes spaced apart in time
    pull_quotes: List[Dict[str, Any]] = []
    used_timestamps: List[float] = []

    for item in scored_candidates:
        if not any(abs(item["start"] - ts) < 3.5 for ts in used_timestamps):
            pull_quotes.append({k: v for k, v in item.items() if k != "score"})
            used_timestamps.append(item["start"])
            if len(pull_quotes) >= 3:
                break

    # If too few spaced quotes, fill up to at least 2 from remaining candidates
    if len(pull_quotes) < 2 and scored_candidates:
        for item in scored_candidates:
            if item not in pull_quotes:
                pull_quotes.append({k: v for k, v in item.items() if k != "score"})
                if len(pull_quotes) >= 2:
                    break

    return {
        "summary_bullets": summary_bullets,
        "pull_quotes": pull_quotes,
    }

