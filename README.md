---
title: SWARAM AI Podcast Tone & Chapter Analyser
emoji: 🎙️
colorFrom: purple
colorTo: indigo
sdk: streamlit
app_file: app.py
pinned: false
---

# SWARAM — AI Podcast Tone & Chapter Analyser

Automated speech-to-text transcription, segment-level emotional tone classification, and semantic chapter segmentation & titling — powered entirely by free, local open-source models with zero paid APIs.

---

## Architecture Overview

SWARAM chains a modular machine learning pipeline exposed via an orchestrator backend and an interactive Streamlit dashboard:

```
Audio Input (.wav, .mp3, .m4a)
       │
       ▼
[1] Audio Preprocessing (16kHz Mono Resampling & Silence Trimming)
       │
       ▼
[2] Speech Transcription (Faster-Whisper / OpenAI Whisper)
       │
       ▼
[3] Emotional Tone Classification (Hugging Face DistilRoBERTa)
       │
       ▼
[4] Semantic Chapter Segmentation (Sentence-Transformers all-MiniLM-L6-v2)
       │
       ▼
[5] Chapter Titling (Seq2Seq Google FLAN-T5-small)
       │
       ▼
[6] Unified JSON Schema & Streamlit Dashboard ("dope.security" Terminal Aesthetic)
```

### Module Directory

- [`src/transcribe.py`](file:///s:/My_Projects/SWARAM/src/transcribe.py): Fast speech transcription with start/end timestamps using Faster-Whisper.
- [`src/emotion.py`](file:///s:/My_Projects/SWARAM/src/emotion.py): Segment-level tone classification (joy, neutral, sadness, surprise, anger, fear) using DistilRoBERTa.
- [`src/chapters.py`](file:///s:/My_Projects/SWARAM/src/chapters.py) (and [`src/segmentation.py`](file:///s:/My_Projects/SWARAM/src/segmentation.py)): Semantic embedding generation and cosine similarity thresholding to cluster topic transitions into chapters.
- [`src/titling.py`](file:///s:/My_Projects/SWARAM/src/titling.py): 3–6 word chapter title generation using beam-searched FLAN-T5.
- [`src/pipeline.py`](file:///s:/My_Projects/SWARAM/src/pipeline.py): End-to-end orchestrator (`process_audio()`, `analyze_podcast()`) with SHA-256 disk caching in `data/cache/`.
- [`app.py`](file:///s:/My_Projects/SWARAM/app.py): Streamlit dashboard featuring the "dope.security" Midnight Terminal Aesthetic, chapter timeline cards, transcript keyword search, and JSON/TXT export buttons.
- [`tests/test_pipeline.py`](file:///s:/My_Projects/SWARAM/tests/test_pipeline.py): Comprehensive unit and integration test suite covering all modules.

---

## Quickstart Setup

### 1. Prerequisites
- **Python**: Version 3.10, 3.11, or 3.12 recommended.
- **FFmpeg**: System binary must be installed and accessible on your `PATH`.
  - Windows: `winget install Gyan.FFmpeg` or `choco install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

### 2. Environment Setup
Clone the repository and create a virtual environment:
```bash
git clone https://github.com/wadherashivankar2-cmd/SWARAM_SE-PM.git
cd SWARAM_SE-PM

python -m venv .venv

# Activate environment:
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
# On Linux / macOS:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Dashboard
```bash
# If using virtual environment directly:
streamlit run app.py
# Or via python module:
python -m streamlit run app.py
```
Open `http://localhost:8501` in your browser. Click **"LOAD SAMPLE PODCAST"** to test with the bundled sample audio or upload your own audio file.

### 5. Run the Test Suite
```bash
python -m unittest tests/test_pipeline.py -v
```

---

## Tech Stack & Open-Source Models

| Capability | Library / Model | Role |
| :--- | :--- | :--- |
| Audio Preprocessing | `librosa`, `soundfile` | Resample to 16kHz mono, trim leading/trailing silence |
| Transcription | `faster-whisper` (`base` model) | Timestamped speech-to-text with CTranslate2 |
| Tone / Emotion | `j-hartmann/emotion-english-distilroberta-base` | Segment emotion and confidence scoring |
| Semantic Segmentation | `all-MiniLM-L6-v2` | Dense sentence embeddings & cosine similarity clustering |
| Chapter Titling | `google/flan-t5-small` | Concise 3–6 word title generation |
| Dashboard UI | `streamlit` | Reactive midnight terminal web UI |
| Caching | SHA-256 file hashing | Disk-based deduplication in `data/cache/` |

---

## License & Compliance
This project was developed for SE&PM coursework using strictly free, open-source models with no proprietary dependencies or paid API keys.
