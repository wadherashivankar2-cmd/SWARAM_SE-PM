"""
SWARAM // Multi-Language Translation Engine.
Translates executive briefs, chapter titles/summaries, and transcripts into 18+ global languages
with instant SHA-256 disk caching (<10ms) and graceful offline fallback.
"""

import copy
import json
import os
from typing import Any, Dict, List, Optional
import requests
from deep_translator import GoogleTranslator

# Curated catalog of supported global and regional languages
LANGUAGE_CATALOG: Dict[str, Dict[str, str]] = {
    "en": {"label": "🇬🇧 English (Original)", "google_code": "en"},
    "hi": {"label": "🇮🇳 Hindi (हिन्दी)", "google_code": "hi"},
    "kn": {"label": "🇮🇳 Kannada (ಕನ್ನಡ)", "google_code": "kn"},
    "es": {"label": "🇪🇸 Spanish — Spain (Español)", "google_code": "es"},
    "es-MX": {"label": "🇲🇽 Spanish — Mexico (Español Mexicano)", "google_code": "es"},
    "de": {"label": "🇩🇪 German (Deutsch)", "google_code": "de"},
    "pt": {"label": "🇧🇷 Portuguese (Português)", "google_code": "pt"},
    "it": {"label": "🇮🇹 Italian (Italiano)", "google_code": "it"},
    "ru": {"label": "🇷🇺 Russian (Русский)", "google_code": "ru"},
    "zh-CN": {"label": "🇨🇳 Chinese Simplified (简体中文)", "google_code": "zh-CN"},
    "ja": {"label": "🇯🇵 Japanese (日本語)", "google_code": "ja"},
    "ko": {"label": "🇰🇷 Korean (한국어)", "google_code": "ko"},
    "tl": {"label": "🇵🇭 Filipino / Tagalog", "google_code": "tl"},
    "el": {"label": "🇬🇷 Greek (Ελληνικά)", "google_code": "el"},
    "la": {"label": "🏛️ Latin (Latina)", "google_code": "la"},
    "sw": {"label": "🇰🇪 Swahili (Kiswahili — East Africa)", "google_code": "sw"},
    "yo": {"label": "🇳🇬 Yoruba (Èdè Yorùbá — West Africa)", "google_code": "yo"},
    "zu": {"label": "🇿🇦 Zulu (isiZulu — Southern Africa)", "google_code": "zu"},
    "am": {"label": "🇪🇹 Amharic (አማርኛ — Horn of Africa)", "google_code": "am"},
}


def get_supported_languages() -> Dict[str, str]:
    """Return dictionary of language_code -> display_label."""
    return {code: info["label"] for code, info in LANGUAGE_CATALOG.items()}


def _translate_single_text(text: str, target_code: str) -> str:
    """
    Translate a single text string using deep-translator with API fallback.
    Falls back gracefully to the original string if network fails or offline.
    """
    clean_text = str(text).strip()
    if not clean_text:
        return text

    # Attempt 1: deep-translator GoogleTranslator
    try:
        translated = GoogleTranslator(source="auto", target=target_code).translate(clean_text)
        if translated:
            return translated
    except Exception:
        pass

    # Attempt 2: Direct Google Translate GTX API fallback
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {"client": "gtx", "sl": "auto", "tl": target_code, "dt": "t", "q": clean_text}
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            translated = "".join([part[0] for part in data[0] if part[0]])
            if translated:
                return translated
    except Exception:
        pass

    # Graceful offline fallback
    return text


def _translate_batch_texts(texts: List[str], target_code: str) -> List[str]:
    """
    Translate a list of texts, attempting batch translation first, then element-wise fallback.
    """
    if not texts:
        return texts

    # Attempt 1: deep-translator batch
    try:
        batch_res = GoogleTranslator(source="auto", target=target_code).translate_batch(texts)
        if batch_res and len(batch_res) == len(texts):
            return [b or orig for b, orig in zip(batch_res, texts)]
    except Exception:
        pass

    # Attempt 2: Element-wise with API fallback
    return [_translate_single_text(t, target_code) for t in texts]


def translate_analysis_result(
    result: Dict[str, Any],
    target_lang_code: str,
    cache_dir: str = "data/cache",
) -> Dict[str, Any]:
    """
    Translate analysis payload (executive brief, chapters, transcript) into target language.

    Caches translations on disk as data/cache/{audio_hash}_{lang_code}.json for <10ms repeat access.
    Gracefully falls back to original content if offline or network connection is unavailable.

    Args:
        result: Original or current analysis dictionary payload.
        target_lang_code: Target ISO language code (e.g., 'hi', 'es', 'zh-CN').
        cache_dir: Directory where cached translated payloads are saved.

    Returns:
        Translated analysis payload dictionary.
    """
    if not result or target_lang_code == "en" or target_lang_code not in LANGUAGE_CATALOG:
        return result

    lang_info = LANGUAGE_CATALOG.get(target_lang_code, {"google_code": target_lang_code})
    google_code = lang_info["google_code"]
    audio_hash = result.get("metadata", {}).get("sha256", "session")
    cache_file = os.path.join(cache_dir, f"{audio_hash}_{target_lang_code}.json")

    # 1. Check disk cache for instantaneous restoration (<10ms)
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    translated = copy.deepcopy(result)

    try:
        # 2. Translate Executive Brief Takeaways & Pull Quotes
        brief = translated.get("executive_brief", {})
        bullets = brief.get("summary_bullets", [])
        if bullets:
            brief["summary_bullets"] = _translate_batch_texts(bullets, google_code)

        pull_quotes = brief.get("pull_quotes", [])
        if pull_quotes:
            quote_texts = [q.get("text", "") for q in pull_quotes]
            translated_quotes = _translate_batch_texts(quote_texts, google_code)
            for q, t_txt in zip(pull_quotes, translated_quotes):
                if t_txt:
                    q["text"] = t_txt

        # 3. Translate Chapters (Title and Text)
        chapters = translated.get("chapters", [])
        for ch in chapters:
            if ch.get("title"):
                ch["title"] = _translate_single_text(ch["title"], google_code)
            if ch.get("text"):
                ch["text"] = _translate_single_text(ch["text"], google_code)

        # 4. Translate Transcript Segments
        segments = translated.get("transcript", [])
        seg_texts = [s.get("text", "") for s in segments]
        if seg_texts:
            translated_texts = _translate_batch_texts(seg_texts, google_code)
            for s, t_txt in zip(segments, translated_texts):
                if t_txt:
                    s["text"] = t_txt

        # 5. Refresh full_text
        translated["full_text"] = " ".join(s.get("text", "").strip() for s in segments)

        # 6. Mark language metadata
        if "metadata" not in translated:
            translated["metadata"] = {}
        translated["metadata"]["language_code"] = target_lang_code
        translated["metadata"]["language_label"] = LANGUAGE_CATALOG[target_lang_code]["label"]
        translated["translated_language"] = target_lang_code

        # 7. Persist to disk cache
        try:
            os.makedirs(cache_dir, exist_ok=True)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(translated, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    except Exception:
        # Graceful fallback: return un-translated result if network is unreachable
        return result

    return translated
