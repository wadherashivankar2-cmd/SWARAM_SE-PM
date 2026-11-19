# SWARAM — Build Blueprint

**Project:** Swaram — AI Podcast Tone & Chapter Analyser
**Goal:** Transcribe audio, detect emotional tone per segment, auto-generate titled chapters, and serve it through a Streamlit UI — using only free, open-source models (no paid APIs).

---

## Instructions for the Agent (Gemini Flash 3.8)

1. Work through the phases below **in order**. Do not skip ahead.
2. After completing each phase, stop and report back using this exact format before moving to the next phase:

```
## Phase X Report
- Status: Done / Blocked / Partial
- Files created/modified: <list>
- What was implemented: <2-3 sentences>
- Issues encountered: <none, or describe>
- Next phase: <name>
```

3. If a phase is blocked (missing dependency, unclear requirement), stop and report the blocker instead of guessing.
4. Keep all code inside the project structure defined in Phase 0 — do not restructure folders without reporting it first.
5. Every library used must be free/open-source. Flag anything that would require a paid API key instead of silently adding it.
6. Write working code with basic error handling at every phase, not placeholder stubs.

---

## Tech Stack Reference

| Stage | Technology | Role |
| --- | --- | --- |
| Audio input/cleanup | Python, FFmpeg, Librosa | Format conversion, noise/silence trim |
| Transcription | Faster-Whisper (OpenAI Whisper) | Speech-to-text with timestamps |
| Emotion/tone detection | Hugging Face DistilRoBERTa emotion model | Classifies each segment's tone |
| Chapter segmentation | Sentence-Transformers (all-MiniLM-L6-v2) | Embeds sentences, detects topic shifts |
| Chapter titling | Small open LLM via Ollama or HF Inference | Generates a title per chapter |
| Speaker separation (optional) | Pyannote.audio | Identifies who is speaking |
| Frontend/UI | Streamlit | Upload audio, view results |
| Deployment | Hugging Face Spaces | Public hosting, live link |

---

## Phase 0 — Project Setup & File Structure

**Goal:** Scaffold the repo so every later phase has a home.

**Tasks:**
1. Create the project folder and initialize Git.
2. Create a virtual environment.
3. Create this file structure:

```
swaram/
  app.py
  requirements.txt
  README.md
  src/
    __init__.py
    transcribe.py
    emotion.py
    chapters.py
    titling.py
    pipeline.py
  data/
    samples/
  tests/
    test_pipeline.py
```

4. Push the empty skeleton to GitHub.

**Acceptance criteria:** Folder structure exists exactly as above; `git log` shows an initial commit.

---

## Phase 1 — Environment & Dependencies

**Goal:** Every library the project needs is installed and verified.

**Tasks:**
1. Add to `requirements.txt`: `faster-whisper`, `transformers`, `sentence-transformers`, `streamlit`, `librosa`, `soundfile`, `ffmpeg-python`, `torch`.
2. Install with `pip install -r requirements.txt`.
3. Install the FFmpeg system binary.
4. Verify imports work with a quick smoke-test script.
5. If using Ollama for titling, install it and pull a small model (e.g. `llama3.2:3b`).

**Acceptance criteria:** A smoke-test script importing every library above runs with no errors.

---

## Phase 2 — Audio Input & Transcription Module

**Goal:** Any audio file in, timestamped transcript out.

**Tasks:**
1. In `src/transcribe.py`, load Faster-Whisper once at import time.
2. Write `transcribe(audio_path)` returning segments: `{start, end, text}`.
3. In `src/pipeline.py`, add preprocessing: resample to 16kHz mono, trim silence.
4. Test on one file from `data/samples/`.

**Acceptance criteria:** Running `transcribe()` on a sample file returns a non-empty list of segments with correct timestamp ordering.

---

## Phase 3 — Emotion/Tone Detection Module

**Goal:** Every transcript segment gets an emotion label.

**Tasks:**
1. In `src/emotion.py`, load the DistilRoBERTa emotion model via Hugging Face `pipeline`.
2. Write `detect_emotion(text)` returning label + confidence score.
3. In `pipeline.py`, apply it to every transcript segment.

**Acceptance criteria:** Each segment object has an `emotion` and `confidence` field after processing a sample file.

---

## Phase 4 — Chapter Segmentation Module

**Goal:** Transcript is split into topic-based chapters.

**Tasks:**
1. In `src/chapters.py`, load `all-MiniLM-L6-v2`.
2. Embed each segment's text.
3. Compute cosine similarity between consecutive segments.
4. Mark a new chapter where similarity drops below a tunable threshold (start at 0.5).
5. Group segments into chapters with start/end times and combined text.

**Acceptance criteria:** A sample file produces 2+ chapters with sensible boundaries (manually reviewed).

---

## Phase 5 — Chapter Titling Module

**Goal:** Every chapter gets a short, descriptive title.

**Tasks:**
1. In `src/titling.py`, send each chapter's text to the local LLM (Ollama API or free HF inference).
2. Use a short fixed prompt: "Give a 3-6 word title for this chapter: {text}".
3. Attach the generated title to each chapter.

**Acceptance criteria:** Every chapter object has a non-empty `title` field that is not a verbatim copy of the chapter text.

---

## Phase 6 — Pipeline Integration (Backend)

**Goal:** One function runs the entire pipeline end to end.

**Tasks:**
1. In `src/pipeline.py`, write `process_audio(audio_path)` that chains: preprocess → transcribe → detect_emotion (per segment) → segment_chapters → title_chapters.
2. Return a single structured result: `{transcript, chapters: [{start, end, title, emotion, text}]}`.
3. Add error handling for missing files, unsupported formats, model load failures.
4. Add basic caching (hash the file, store results in `data/cache/`) so repeat runs don't reprocess.

**Acceptance criteria:** `process_audio()` on a sample file returns the full structured result in one call, with no manual steps between modules.

---

## Phase 7 — Streamlit Frontend

**Goal:** A usable UI wraps the pipeline.

**Tasks:**
1. In `app.py`, add a file uploader.
2. On upload, call `process_audio()` with a progress spinner.
3. Display: full transcript, color-coded emotion timeline, expandable chapter list with titles/timestamps.
4. Add a search box that filters transcript lines and jumps to timestamp.
5. Add an audio player synced to the transcript.

**Acceptance criteria:** `streamlit run app.py` launches a working app that accepts an upload and displays all four elements above.

---

## Phase 8 — Testing & QA

**Goal:** The pipeline is verified against real variation, not just one sample.

**Tasks:**
1. Write unit tests in `tests/test_pipeline.py` covering each module.
2. Run the full pipeline on 5+ varied audio files (length, accent, noise).
3. Log Word Error Rate for transcription against a manually corrected reference.
4. Manually review 20-30 segments for emotion accuracy.
5. Review chapter boundaries on 3+ files.
6. Fix bugs found before moving on.

**Acceptance criteria:** All unit tests pass; results across 5+ files are logged in a short QA summary.

---

## Phase 9 — Production Deployment

**Goal:** A live, shareable link exists.

**Tasks:**
1. Pin dependency versions in `requirements.txt`.
2. Push the repo to GitHub with a `.gitignore` excluding large cache/sample files.
3. Create a free Hugging Face Space (Streamlit SDK) connected to the repo.
4. Confirm the live URL works end to end with a fresh upload.
5. Add the live link and a demo screenshot/GIF to `README.md`.

**Acceptance criteria:** The Hugging Face Space URL is live and a fresh audio upload produces correct output.

---

## Phase 10 (Optional) — Scalability

**Goal:** Harden the project beyond a demo, only if time allows.

**Tasks:**
1. Move `process_audio()` to a background task queue (Celery+Redis or `asyncio`).
2. Support batch/queued uploads.
3. Use quantized Whisper variants to cut memory and speed up inference.
4. Replace file-based caching with a lightweight free database (SQLite or free-tier Supabase/PostgreSQL).
5. Split into a stateless FastAPI backend + separate frontend for horizontal scaling.
6. Add a language selector and matching emotion model for multilingual support.

**Acceptance criteria:** Each item above is implemented independently and reported as its own sub-phase — do not bundle them into one report.
  