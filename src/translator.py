"""
SWARAM // Multi-Language Translation Engine.
Translates executive briefs, chapter titles/summaries, and transcripts into 55+ global languages
with instant SHA-256 disk caching (<10ms) and graceful offline fallback.
"""

import copy
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests
from deep_translator import GoogleTranslator

# Curated catalog of 55+ supported global, Indian, European, Asian, and African languages
LANGUAGE_CATALOG: Dict[str, Dict[str, str]] = {
    # Indian & South Asian (14)
    "en": {"label": "🇬🇧 English (Original)", "google_code": "en"},
    "hi": {"label": "🇮🇳 Hindi (हिन्दी)", "google_code": "hi"},
    "kn": {"label": "🇮🇳 Kannada (ಕನ್ನಡ)", "google_code": "kn"},
    "ta": {"label": "🇮🇳 Tamil (தமிழ்)", "google_code": "ta"},
    "te": {"label": "🇮🇳 Telugu (తెలుగు)", "google_code": "te"},
    "ml": {"label": "🇮🇳 Malayalam (മലയാളം)", "google_code": "ml"},
    "mr": {"label": "🇮🇳 Marathi (मराठी)", "google_code": "mr"},
    "bn": {"label": "🇮🇳 Bengali (বাংলা)", "google_code": "bn"},
    "gu": {"label": "🇮🇳 Gujarati (ગુજરાતી)", "google_code": "gu"},
    "pa": {"label": "🇮🇳 Punjabi (ਪੰਜਾਬੀ)", "google_code": "pa"},
    "or": {"label": "🇮🇳 Odia (ଓଡ଼ିଆ)", "google_code": "or"},
    "ur": {"label": "🇵🇰 Urdu (اردو)", "google_code": "ur"},
    "ne": {"label": "🇳🇵 Nepali (नेपाली)", "google_code": "ne"},
    "si": {"label": "🇱🇰 Sinhala (සිංහල)", "google_code": "si"},

    # European & Classical (18)
    "es": {"label": "🇪🇸 Spanish — Spain (Español)", "google_code": "es"},
    "es-MX": {"label": "🇲🇽 Spanish — Mexico (Español Mexicano)", "google_code": "es"},
    "de": {"label": "🇩🇪 German (Deutsch)", "google_code": "de"},
    "fr": {"label": "🇫🇷 French (Français)", "google_code": "fr"},
    "pt": {"label": "🇧🇷 Portuguese (Português)", "google_code": "pt"},
    "it": {"label": "🇮🇹 Italian (Italiano)", "google_code": "it"},
    "ru": {"label": "🇷🇺 Russian (Русский)", "google_code": "ru"},
    "nl": {"label": "🇳🇱 Dutch (Nederlands)", "google_code": "nl"},
    "pl": {"label": "🇵🇱 Polish (Polski)", "google_code": "pl"},
    "uk": {"label": "🇺🇦 Ukrainian (Українська)", "google_code": "uk"},
    "sv": {"label": "🇸🇪 Swedish (Svenska)", "google_code": "sv"},
    "no": {"label": "🇳🇴 Norwegian (Norsk)", "google_code": "no"},
    "da": {"label": "🇩🇰 Danish (Dansk)", "google_code": "da"},
    "fi": {"label": "🇫🇮 Finnish (Suomi)", "google_code": "fi"},
    "el": {"label": "🇬🇷 Greek (Ελληνικά)", "google_code": "el"},
    "ro": {"label": "🇷🇴 Romanian (Română)", "google_code": "ro"},
    "cs": {"label": "🇨🇿 Czech (Čeština)", "google_code": "cs"},
    "la": {"label": "🏛️ Latin (Latina)", "google_code": "la"},

    # East & Southeast Asian (10)
    "zh-CN": {"label": "🇨🇳 Chinese Simplified (简体中文)", "google_code": "zh-CN"},
    "zh-TW": {"label": "🇨🇼 Chinese Traditional (繁體中文)", "google_code": "zh-TW"},
    "ja": {"label": "🇯🇵 Japanese (日本語)", "google_code": "ja"},
    "ko": {"label": "🇰🇷 Korean (한국어)", "google_code": "ko"},
    "tl": {"label": "🇵🇭 Filipino / Tagalog", "google_code": "tl"},
    "vi": {"label": "🇻🇳 Vietnamese (Tiếng Việt)", "google_code": "vi"},
    "th": {"label": "🇹🇭 Thai (ไทย)", "google_code": "th"},
    "id": {"label": "🇮🇩 Indonesian (Bahasa Indonesia)", "google_code": "id"},
    "ms": {"label": "🇲🇾 Malay (Bahasa Melayu)", "google_code": "ms"},
    "my": {"label": "🇲🇲 Myanmar / Burmese (မြန်မာ)", "google_code": "my"},

    # Middle Eastern & Central Asian (6)
    "ar": {"label": "🇸🇦 Arabic (العربية)", "google_code": "ar"},
    "tr": {"label": "🇹🇷 Turkish (Türkçe)", "google_code": "tr"},
    "fa": {"label": "🇮🇷 Persian / Farsi (فارسی)", "google_code": "fa"},
    "he": {"label": "🇮🇱 Hebrew (עברית)", "google_code": "iw"},
    "kk": {"label": "🇰🇿 Kazakh (Қазақша)", "google_code": "kk"},
    "uz": {"label": "🇺🇿 Uzbek (Oʻzbekcha)", "google_code": "uz"},

    # African Languages (8)
    "sw": {"label": "🇰🇪 Swahili (Kiswahili — East Africa)", "google_code": "sw"},
    "yo": {"label": "🇳🇬 Yoruba (Èdè Yorùbá — West Africa)", "google_code": "yo"},
    "zu": {"label": "🇿🇦 Zulu (isiZulu — Southern Africa)", "google_code": "zu"},
    "am": {"label": "🇪🇹 Amharic (አማርኛ — Horn of Africa)", "google_code": "am"},
    "ha": {"label": "🇳🇬 Hausa (Harshen Hausa — West Africa)", "google_code": "ha"},
    "ig": {"label": "🇳🇬 Igbo (Asụsụ Igbo — West Africa)", "google_code": "ig"},
    "so": {"label": "🇸🇴 Somali (Af-Soomaali — Horn of Africa)", "google_code": "so"},
    "af": {"label": "🇿🇦 Afrikaans (Southern Africa)", "google_code": "af"},
}

SUPPORTED_LANGUAGES: Dict[str, str] = {code: info["label"] for code, info in LANGUAGE_CATALOG.items()}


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
        target_lang_code: Target ISO language code (e.g., 'hi', 'es', 'es-MX', 'kn').
        cache_dir: Directory where cached translated payloads are saved.

    Returns:
        Translated analysis payload dictionary.
    """
    if not result or target_lang_code == "en" or target_lang_code not in LANGUAGE_CATALOG:
        return result

    Path(cache_dir).mkdir(parents=True, exist_ok=True)

    lang_info = LANGUAGE_CATALOG.get(target_lang_code, {"google_code": target_lang_code})
    google_code = lang_info.get("google_code", target_lang_code)
    # Ensure regional variants like es-MX cleanly strip to 'es' when calling GoogleTranslator
    if target_lang_code.startswith("es-") or google_code.startswith("es-"):
        google_code = "es"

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
            quote_texts = [q.get("quote", "") for q in pull_quotes]
            translated_quotes = _translate_batch_texts(quote_texts, google_code)
            for q, t_text in zip(pull_quotes, translated_quotes):
                q["quote"] = t_text

        # 3. Translate Chapters (Titles & Summaries)
        chapters = translated.get("chapters", [])
        if chapters:
            titles = [ch.get("title", "") for ch in chapters]
            summaries = [ch.get("text", "") for ch in chapters]
            translated_titles = _translate_batch_texts(titles, google_code)
            translated_summaries = _translate_batch_texts(summaries, google_code)

            for ch, t_title, t_sum in zip(chapters, translated_titles, translated_summaries):
                ch["title"] = t_title
                ch["text"] = t_sum

        # 4. Translate Transcript Segments
        transcript = translated.get("transcript", [])
        if transcript:
            seg_texts = [s.get("text", "") for s in transcript]
            translated_segs = _translate_batch_texts(seg_texts, google_code)
            for s, t_text in zip(transcript, translated_segs):
                s["text"] = t_text

        # 5. Update Language Metadata Tag
        translated["metadata"]["language_code"] = target_lang_code
        translated["metadata"]["language_label"] = lang_info.get("label", target_lang_code)

        # 6. Save Translated Result to Disk Cache
        try:
            os.makedirs(cache_dir, exist_ok=True)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(translated, f, indent=2, ensure_ascii=False)
        except OSError:
            pass

    except Exception:
        # Graceful fallback on network exception
        return result

    return translated
