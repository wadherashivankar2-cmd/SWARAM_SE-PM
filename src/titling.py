"""
Chapter Titling Module using lightweight open-source Seq2Seq model (google/flan-t5-small).
"""

import os
from typing import Any, Dict, List, Optional, Tuple
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

MODEL_NAME = os.getenv("TITLING_MODEL_NAME", "google/flan-t5-small")

_tokenizer: Optional[AutoTokenizer] = None
_model: Optional[AutoModelForSeq2SeqLM] = None


def get_titling_model() -> Tuple[AutoTokenizer, AutoModelForSeq2SeqLM]:
    """
    Get or initialize the tokenizer and Seq2SeqLM model singleton.

    Returns:
        Tuple of (AutoTokenizer, AutoModelForSeq2SeqLM).
    """
    global _tokenizer, _model
    if _tokenizer is None:
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    if _model is None:
        _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    return _tokenizer, _model


# Load tokenizer and model once at import time
tokenizer, model = get_titling_model()


def generate_title(text: str) -> str:
    """
    Generate a concise 3-6 word descriptive title for a chapter text using FLAN-T5.

    Args:
        text: Combined text of the chapter.

    Returns:
        A concise, non-empty title string.
    """
    clean_text = text.strip() if text else ""
    if not clean_text:
        return "Untitled Chapter"

    tok, mdl = get_titling_model()
    prompt = f"Give a 3-6 word title for this chapter: {clean_text}"
    inputs = tok(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )
    outputs = mdl.generate(
        **inputs,
        max_new_tokens=20,
        num_beams=2,
        early_stopping=True,
    )
    title = tok.decode(outputs[0], skip_special_tokens=True).strip()

    # Clean up any surrounding quotes
    title = title.strip('"\'')

    # Fallback if model output is empty or identical to verbatim input
    if not title:
        title = "Chapter Summary"
    elif title.lower() == clean_text.lower():
        words = clean_text.split()
        title = " ".join(words[:5]).title() if words else "Chapter Overview"

    return title


def title_chapter(chapter: Dict[str, Any]) -> Dict[str, Any]:
    """
    Attach a generated title to an individual chapter dictionary.

    Args:
        chapter: Chapter dictionary containing at least a 'text' field.

    Returns:
        The updated chapter dictionary with 'title' field populated.
    """
    chapter_text = chapter.get("text", "")
    chapter["title"] = generate_title(chapter_text)
    return chapter


def title_chapters(chapters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generate and attach titles to a list of chapters.

    Args:
        chapters: List of chapter dictionaries.

    Returns:
        The updated list of chapters where each has a non-empty 'title'.
    """
    for ch in chapters:
        title_chapter(ch)
    return chapters
