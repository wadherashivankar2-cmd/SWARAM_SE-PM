"""
Semantic Chapter Segmentation Module (alias to src.chapters).
"""

from src.chapters import (
    DEFAULT_THRESHOLD,
    compute_segment_similarities,
    embedding_model,
    get_embedding_model,
    segment_chapters,
)

__all__ = [
    "DEFAULT_THRESHOLD",
    "compute_segment_similarities",
    "embedding_model",
    "get_embedding_model",
    "segment_chapters",
]
