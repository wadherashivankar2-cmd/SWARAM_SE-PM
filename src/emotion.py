"""
Emotion and Tone Detection Module using Hugging Face DistilRoBERTa.
"""

import os
from typing import Any, Dict, Optional, Tuple, Union
from transformers import pipeline

# Model configuration
DEFAULT_MODEL = "j-hartmann/emotion-english-distilroberta-base"
MODEL_NAME = os.getenv("EMOTION_MODEL_NAME", DEFAULT_MODEL)

_classifier = None


def get_emotion_model():
    """
    Get or initialize the Hugging Face emotion classifier pipeline singleton.

    Returns:
        The loaded pipeline object.
    """
    global _classifier
    if _classifier is None:
        _classifier = pipeline(
            "text-classification",
            model=MODEL_NAME,
        )
    return _classifier


# Load DistilRoBERTa emotion model once via Hugging Face pipeline
emotion_classifier = get_emotion_model()


class EmotionResult(tuple):
    """
    Emotion detection result tuple (label, confidence).
    Supports:
    - Tuple unpacking: label, score = result
    - Dictionary-style access: result['emotion'], result['confidence']
    - Attribute access: result.emotion, result.confidence
    - Export to dictionary: result.to_dict()
    """

    def __new__(cls, label: str, score: float):
        return super().__new__(cls, (label, score))

    @property
    def emotion(self) -> str:
        return self[0]

    @property
    def label(self) -> str:
        return self[0]

    @property
    def confidence(self) -> float:
        return self[1]

    @property
    def score(self) -> float:
        return self[1]

    def __getitem__(self, item: Union[int, slice, str]) -> Any:
        if isinstance(item, str):
            if item in ("emotion", "label"):
                return self[0]
            if item in ("confidence", "score"):
                return self[1]
            raise KeyError(f"Invalid key: {item}")
        return super().__getitem__(item)

    def get(self, key: str, default: Any = None) -> Any:
        if key in ("emotion", "label"):
            return self[0]
        if key in ("confidence", "score"):
            return self[1]
        return default

    def __contains__(self, item: Any) -> bool:
        if item in ("emotion", "label", "confidence", "score"):
            return True
        return super().__contains__(item)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "emotion": self[0],
            "confidence": self[1],
            "label": self[0],
            "score": self[1],
        }

    def __repr__(self) -> str:
        return f"EmotionResult(emotion={self[0]!r}, confidence={self[1]!r})"


def detect_emotion(text: str) -> EmotionResult:
    """
    Detect the emotional tone of the given text segment.

    Args:
        text: Input text string.

    Returns:
        EmotionResult containing (label, confidence score).
    """
    cleaned_text = text.strip() if text else ""
    if not cleaned_text:
        return EmotionResult(label="neutral", score=1.0)

    classifier = get_emotion_model()
    predictions = classifier(cleaned_text, truncation=True)
    if not predictions:
        return EmotionResult(label="neutral", score=0.0)

    top_pred = predictions[0]
    label = str(top_pred.get("label", "neutral")).lower()
    score = round(float(top_pred.get("score", 0.0)), 4)

    return EmotionResult(label=label, score=score)
