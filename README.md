---
title: SWARAM AI Podcast Cognition & Chapter Studio
emoji: 🎙️
colorFrom: yellow
colorTo: indigo
sdk: streamlit
app_file: app.py
pinned: false
---

# SWARAM // Signals, not noise.
### Local-First AI Audio Cognition, Affective Analytics & Multilingual Knowledge Studio

SWARAM delivers end-to-end podcast and audio intelligence—including timestamped speech-to-text, segment-level affective prosody, semantic chapter boundaries, beam-searched chapter titling, and an interactive knowledge studio—powered **100% by local, open-source neural models with zero paid APIs**.

---

## 1. Architecture Overview // 4-Stage Local Neural Pipeline

SWARAM chains a modular, locally hosted machine learning pipeline with zero cloud dependencies:

```
                  Raw Audio Stream (.wav, .mp3, .m4a, .flac, .ogg)
                                         │
                                         ▼
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │ STAGE 01: WHISPER ASR (Faster-Whisper / OpenAI Whisper CTranslate2)          │
 │ Timestamped word/segment transcription, voice activity detection, confidence  │
 └───────────────────────────────────────┬───────────────────────────────────────┘
                                         │
                                         ▼
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │ STAGE 02: DISTILROBERTA AFFECT (j-hartmann/emotion-english-distilroberta-base)│
 │ Segment tone classification (joy, neutral, sadness, surprise, anger, fear)    │
 └───────────────────────────────────────┬───────────────────────────────────────┘
                                         │
                                         ▼
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │ STAGE 03: MINILM-L6 CHUNKER (Sentence-Transformers all-MiniLM-L6-v2)          │
 │ Dense vector embeddings, cosine distance thresholding & topic boundary chunks │
 └───────────────────────────────────────┬───────────────────────────────────────┘
                                         │
                                         ▼
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │ STAGE 04: FLAN-T5 SYNTHESIS (Google FLAN-T5-small Seq2Seq)                   │
 │ Beam-searched 3–6 word chapter titles, executive briefs, and takeaways        │
 └───────────────────────────────────────┬───────────────────────────────────────┘
                                         │
                                         ▼
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │ COGNITION ENGINE // 75-20-5 High-Contrast Studio Dashboard                    │
 │ WebAudio Waveform, Telemetry Ribbon, Concept Network, & 56-Language Engine    │
 └───────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Key Features

- **● 100% Local On-Device Inference**: Runs fully offline with zero telemetry or paid third-party API dependencies.
- **🌐 56-Language Multilingual Cognition Catalog**: Localize executive briefs, chapter titles, summaries, and transcripts into 56 languages (including 14 Indian languages with native scripts: Hindi, Kannada, Tamil, Telugu, Malayalam, Marathi, Bengali, Gujarati, Punjabi, Odia, Urdu, Assamese, Sanskrit, Nepali; European, Asian, and African languages) with instant SHA-256 disk caching (`<10ms` repeat access).
- **🎨 Solar Yellow-Gold 75% / 20% / 5% Design Architecture**:
  - `dark` (**Solar Obsidian**): `#0B0C10` (75% canvas), `#151821` (20% elevated cards), `#FACC15` (5% yellow-gold focal accent with `#0B0C10` dark ink on filled buttons).
  - `light` (**Ivory & Amber**): `#F7F5EE` canvas, `#FFFFFF` cards, `#D97706` amber accent.
  - `vibrant` (**Midnight Gold & Magenta**): `#0E0918` canvas, `#19112B` cards, `#FDE047` neon accent.
- **🕸️ Interactive SVG Semantic Concept & Speaker Network**: Responsive inline vector knowledge graph connecting center topics with radial chapter and speaker nodes via smooth cubic Bézier flow curves (`stroke="url(#swaram-flow)"`).
- **📖 Full-Screen Structured Reading & Notes Studio**: Deep-reading workspace with executive takeaways, chapter pacing tables, affective distribution charts, and speaker attribution (`SPEAKER 01`, `SPEAKER 02`).
- **🖨️ Multi-Format Cognition Exports**:
  - Raw JSON Cognition Schema (`.json`)
  - Formatted Markdown Notes (`.md`)
  - Subtitle Timestamps (`.srt`)
  - **Executive Research Dossier (`.html`)**: Complete standalone, print-ready dossier with built-in PDF print styling (`window.print()`).
- **⌨️ Workstation Keyboard Shortcuts**: `Space` to Play/Pause WebAudio waveform player anywhere on the page, `Left Arrow` / `Right Arrow` for -5s/+5s seeking, and floating dock `↑ SCROLL TO TOP`.

---

## 3. 3-Step Quickstart

### Step 1: Clone Repository & Create Virtual Environment
```bash
git clone https://github.com/wadherashivankar2-cmd/SWARAM_SE-PM.git
cd SWARAM_SE-PM

python -m venv .venv

# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On Linux / macOS:
source .venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```
*(Ensure FFmpeg is installed and on your system `PATH`: `winget install Gyan.FFmpeg` on Windows, or `brew install ffmpeg` on macOS).*

### Step 3: Launch SWARAM Studio
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser. Click **"LOAD SAMPLE PODCAST"** to test immediately or upload your own audio stream.

---

## 4. Run Test Suite

Run the full automated test suite (pipeline validation, emotion classification, chapter segmentation, titling, caching, and design tokens):

```bash
python -m pytest tests/ -v
```

---

## 5. Technology Stack & Local Neural Models

| Component | Library / Model | Purpose |
| :--- | :--- | :--- |
| **Audio Processing** | `librosa`, `soundfile` | 16kHz mono resampling, silence trimming, and energy analysis |
| **Transcription** | `faster-whisper` (`base` / `small` / `tiny`) | Timestamped Whisper ASR via CTranslate2 |
| **Affective Analysis** | `distilroberta-base` | Segment-level 6-emotion classification & confidence scoring |
| **Semantic Chunker** | `all-MiniLM-L6-v2` | Sentence embeddings & cosine similarity topic segmentation |
| **Executive Titling** | `google/flan-t5-small` | Beam-searched 3–6 word chapter titling and executive summaries |
| **Localization** | `deep-translator` | 56-language offline-first catalog with SHA-256 caching |
| **Dashboard UI** | `streamlit`, HTML5 Canvas, SVG | 75/20/5 SonarGrid engine, interactive audio deck, reading studio |
| **Data Architecture** | SHA-256 hashing | `<10ms` cache hits for audio analyses and translated payloads |

---

## 6. License & Coursework Compliance

Developed for SE&PM coursework. Built strictly with free, permissively licensed open-source neural weights and tools. No paid APIs, no tracking, and no external data leaks.
