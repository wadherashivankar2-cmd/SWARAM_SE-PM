"""
Semantic Chapter Segmentation Module using Sentence-Transformers.
"""

import os
from typing import Any, Dict, List, Optional
from sentence_transformers import SentenceTransformer, util

# Model and threshold configuration
MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
DEFAULT_THRESHOLD = float(os.getenv("CHAPTER_SIMILARITY_THRESHOLD", "0.5"))

_embedding_model: Optional[SentenceTransformer] = None


def get_embedding_model() -> SentenceTransformer:
    """
    Get or initialize the SentenceTransformer model singleton.

    Returns:
        The loaded SentenceTransformer instance.
    """
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer(MODEL_NAME)
    return _embedding_model


# Load sentence transformer model once at import time
embedding_model = get_embedding_model()


def compute_segment_similarities(
    segments: List[Dict[str, Any]],
) -> List[float]:
    """
    Compute cosine similarity between consecutive segments.

    Args:
        segments: List of segment dictionaries with 'text' field.

    Returns:
        List of float similarities of length len(segments) - 1.
    """
    if len(segments) <= 1:
        return []

    texts = [seg.get("text", "").strip() for seg in segments]
    model = get_embedding_model()
    embeddings = model.encode(texts, convert_to_tensor=True)

    similarities: List[float] = []
    for i in range(len(texts) - 1):
        sim = util.cos_sim(embeddings[i], embeddings[i + 1]).item()
        similarities.append(float(sim))

    return similarities


def segment_chapters(
    segments: List[Dict[str, Any]],
    similarity_threshold: float = DEFAULT_THRESHOLD,
) -> List[Dict[str, Any]]:
    """
    Group transcript segments into chapters based on semantic similarity drops.

    Args:
        segments: List of segment dictionaries containing 'start', 'end', and 'text'.
        similarity_threshold: Cosine similarity cutoff below which a new chapter begins (default: 0.5).

    Returns:
        List of chapter dictionaries containing:
        - 'id': integer chapter identifier
        - 'start': float start time
        - 'end': float end time
        - 'text': combined chapter text
        - 'segments': list of segment objects in this chapter
    """
    if not segments:
        return []

    if len(segments) == 1:
        seg = segments[0]
        return [{
            "id": 1,
            "start": seg.get("start", 0.0),
            "end": seg.get("end", 0.0),
            "text": seg.get("text", "").strip(),
            "segments": [seg],
        }]

    # Compute similarity between consecutive segments
    similarities = compute_segment_similarities(segments)

    chapters: List[Dict[str, Any]] = []
    current_chapter_segments: List[Dict[str, Any]] = [segments[0]]

    for i, sim in enumerate(similarities):
        next_segment = segments[i + 1]
        if sim < similarity_threshold:
            # Topic boundary detected: close current chapter
            chapter_text = " ".join(s.get("text", "").strip() for s in current_chapter_segments)
            chapters.append({
                "id": len(chapters) + 1,
                "start": current_chapter_segments[0].get("start", 0.0),
                "end": current_chapter_segments[-1].get("end", 0.0),
                "text": chapter_text,
                "segments": current_chapter_segments,
            })
            current_chapter_segments = [next_segment]
        else:
            current_chapter_segments.append(next_segment)

    # Append final chapter
    if current_chapter_segments:
        chapter_text = " ".join(s.get("text", "").strip() for s in current_chapter_segments)
        chapters.append({
            "id": len(chapters) + 1,
            "start": current_chapter_segments[0].get("start", 0.0),
            "end": current_chapter_segments[-1].get("end", 0.0),
            "text": chapter_text,
            "segments": current_chapter_segments,
        })

    return chapters
