"""
Unit and integration tests for SWARAM audio processing, transcription, and emotion detection.
"""

import os
import unittest
import soundfile as sf
from src.emotion import detect_emotion
from src.pipeline import (
    apply_emotions_to_segments,
    load_and_preprocess_audio,
    preprocess_audio,
    process_audio_transcription_and_emotion,
)
from src.transcribe import transcribe


class TestPhase2AudioAndTranscription(unittest.TestCase):
    def setUp(self):
        self.sample_path = os.path.join("data", "samples", "sample.wav")
        self.assertTrue(
            os.path.exists(self.sample_path),
            f"Sample audio file not found at {self.sample_path}",
        )

    def test_audio_preprocessing_load(self):
        audio_data, sr = load_and_preprocess_audio(self.sample_path, target_sr=16000)
        self.assertEqual(sr, 16000)
        self.assertEqual(audio_data.ndim, 1)  # mono
        self.assertGreater(len(audio_data), 0)

    def test_audio_preprocessing_file(self):
        processed_path = preprocess_audio(self.sample_path)
        try:
            self.assertTrue(os.path.exists(processed_path))
            info = sf.info(processed_path)
            self.assertEqual(info.samplerate, 16000)
            self.assertEqual(info.channels, 1)
            self.assertGreater(info.duration, 0)
        finally:
            if os.path.exists(processed_path):
                os.remove(processed_path)

    def test_transcribe_sample_file(self):
        # Run transcription on raw sample file
        segments = transcribe(self.sample_path)

        self.assertIsInstance(segments, list)
        self.assertGreater(len(segments), 0, "Segments list should not be empty")

        prev_start = -1.0
        for seg in segments:
            self.assertIn("start", seg)
            self.assertIn("end", seg)
            self.assertIn("text", seg)
            self.assertIsInstance(seg["start"], (int, float))
            self.assertIsInstance(seg["end"], (int, float))
            self.assertIsInstance(seg["text"], str)
            self.assertGreater(len(seg["text"]), 0)
            self.assertLessEqual(seg["start"], seg["end"])
            self.assertGreaterEqual(
                seg["start"],
                prev_start,
                "Segments must be in chronological order",
            )
            prev_start = seg["start"]

    def test_transcribe_preprocessed_file(self):
        # Run transcription on preprocessed audio
        processed_path = preprocess_audio(self.sample_path)
        try:
            segments = transcribe(processed_path)
            self.assertIsInstance(segments, list)
            self.assertGreater(len(segments), 0)
            for seg in segments:
                self.assertLessEqual(seg["start"], seg["end"])
                self.assertGreater(len(seg["text"]), 0)
        finally:
            if os.path.exists(processed_path):
                os.remove(processed_path)


class TestPhase3EmotionDetection(unittest.TestCase):
    def setUp(self):
        self.sample_path = os.path.join("data", "samples", "sample.wav")

    def test_detect_emotion_single_text(self):
        result = detect_emotion("I am incredibly happy with this amazing achievement!")
        self.assertIn("emotion", result)
        self.assertIn("confidence", result)
        self.assertIsInstance(result["emotion"], str)
        self.assertIsInstance(result["confidence"], float)
        self.assertEqual(result["emotion"], "joy")
        self.assertGreater(result["confidence"], 0.5)

        # Verify tuple unpacking and attribute access
        label, score = result
        self.assertEqual(label, "joy")
        self.assertAlmostEqual(score, result.confidence)

    def test_apply_emotions_to_segments(self):
        mock_segments = [
            {"start": 0.0, "end": 2.0, "text": "I am so joyful and thrilled today!"},
            {"start": 2.0, "end": 4.0, "text": "This is terrible and frightening news."},
        ]
        enriched = apply_emotions_to_segments(mock_segments)
        self.assertEqual(len(enriched), 2)
        for seg in enriched:
            self.assertIn("emotion", seg)
            self.assertIn("confidence", seg)
            self.assertIsInstance(seg["emotion"], str)
            self.assertIsInstance(seg["confidence"], float)
        self.assertEqual(enriched[0]["emotion"], "joy")

    def test_process_audio_transcription_and_emotion_acceptance(self):
        # End-to-end Phase 3 acceptance test on sample file
        results = process_audio_transcription_and_emotion(self.sample_path)
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0, "Should return segments from sample file")

        for seg in results:
            self.assertIn("start", seg)
            self.assertIn("end", seg)
            self.assertIn("text", seg)
            self.assertIn("emotion", seg)
            self.assertIn("confidence", seg)
            self.assertIsInstance(seg["emotion"], str)
            self.assertIsInstance(seg["confidence"], float)
            self.assertGreater(len(seg["emotion"]), 0)
            self.assertGreater(seg["confidence"], 0.0)


class TestPhase4ChapterSegmentation(unittest.TestCase):
    def setUp(self):
        self.sample_path = os.path.join("data", "samples", "sample.wav")

    def test_segment_chapters_mock(self):
        from src.chapters import segment_chapters

        mock_segments = [
            {"start": 0.0, "end": 5.0, "text": "Machine learning models learn patterns from training data."},
            {"start": 5.0, "end": 10.0, "text": "Deep neural networks are machine learning models with multiple layers."},
            {"start": 10.0, "end": 15.0, "text": "The recipe requires flour, sugar, and baking powder."},
            {"start": 15.0, "end": 20.0, "text": "Mix the dry baking ingredients with fresh milk and eggs."},
        ]

        chapters = segment_chapters(mock_segments, similarity_threshold=0.35)
        self.assertEqual(len(chapters), 2, "Expected 2 distinct chapters for ML vs Baking")
        self.assertEqual(chapters[0]["start"], 0.0)
        self.assertEqual(chapters[0]["end"], 10.0)
        self.assertIn("Machine learning", chapters[0]["text"])
        self.assertEqual(chapters[1]["start"], 10.0)
        self.assertEqual(chapters[1]["end"], 20.0)
        self.assertIn("recipe", chapters[1]["text"])

    def test_segmentation_alias_import(self):
        from src.segmentation import segment_chapters as seg_chapters
        from src.chapters import segment_chapters as ch_chapters
        self.assertIs(seg_chapters, ch_chapters)

    def test_process_audio_chapters_acceptance(self):
        from src.pipeline import process_audio_chapters

        # End-to-end Phase 4 acceptance test on sample file
        result = process_audio_chapters(self.sample_path, similarity_threshold=0.5)
        self.assertIn("segments", result)
        self.assertIn("chapters", result)

        chapters = result["chapters"]
        # Acceptance criteria: sample file produces 2+ chapters
        self.assertGreaterEqual(len(chapters), 2, "Sample file must produce 2+ chapters")

        for idx, chapter in enumerate(chapters):
            self.assertIn("id", chapter)
            self.assertIn("start", chapter)
            self.assertIn("end", chapter)
            self.assertIn("text", chapter)
            self.assertIn("segments", chapter)
            self.assertGreater(len(chapter["text"]), 0)
            self.assertLessEqual(chapter["start"], chapter["end"])
            if idx > 0:
                self.assertGreaterEqual(chapter["start"], chapters[idx - 1]["start"])


class TestPhase5ChapterTitling(unittest.TestCase):
    def setUp(self):
        self.sample_path = os.path.join("data", "samples", "sample.wav")

    def test_generate_title_single_text(self):
        from src.titling import generate_title

        sample_text = (
            "Welcome to Swaram. Today we are discussing artificial intelligence and podcast analysis."
        )
        title = generate_title(sample_text)
        self.assertIsInstance(title, str)
        self.assertGreater(len(title), 0, "Title must not be empty")
        self.assertNotEqual(
            title.strip().lower(),
            sample_text.strip().lower(),
            "Title must not be a verbatim copy of the chapter text",
        )

    def test_title_chapters_list(self):
        from src.titling import title_chapters

        mock_chapters = [
            {"id": 1, "start": 0.0, "end": 5.0, "text": "Deep neural networks are machine learning models with multiple layers."},
            {"id": 2, "start": 5.0, "end": 10.0, "text": "Mix the dry baking ingredients with fresh milk and eggs."},
        ]
        titled = title_chapters(mock_chapters)
        for ch in titled:
            self.assertIn("title", ch)
            self.assertGreater(len(ch["title"]), 0)
            self.assertNotEqual(ch["title"].lower(), ch["text"].lower())

    def test_process_audio_chapters_with_titles_acceptance(self):
        from src.pipeline import process_audio_chapters

        # End-to-end Phase 5 acceptance test on sample file
        result = process_audio_chapters(self.sample_path, generate_titles=True)
        self.assertIn("chapters", result)
        chapters = result["chapters"]
        self.assertGreaterEqual(len(chapters), 2)

        for ch in chapters:
            self.assertIn("title", ch)
            self.assertIsInstance(ch["title"], str)
            self.assertGreater(len(ch["title"]), 0, "Every chapter must have a non-empty title")
            self.assertNotEqual(
                ch["title"].strip().lower(),
                ch["text"].strip().lower(),
                "Title must not be a verbatim copy of the chapter text",
            )


class TestPhase6PipelineIntegration(unittest.TestCase):
    def setUp(self):
        self.sample_path = os.path.join("data", "samples", "sample.wav")
        self.test_cache_dir = os.path.join("data", "test_cache")
        os.makedirs(self.test_cache_dir, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.test_cache_dir):
            import shutil
            shutil.rmtree(self.test_cache_dir, ignore_errors=True)

    def test_process_audio_end_to_end_acceptance(self):
        from src.pipeline import process_audio

        payload = process_audio(self.sample_path, use_cache=False)

        # 1. Check top-level structure
        self.assertIn("metadata", payload)
        self.assertIn("transcript", payload)
        self.assertIn("full_text", payload)
        self.assertIn("chapters", payload)
        self.assertIn("tone_summary", payload)

        # 2. Check metadata
        meta = payload["metadata"]
        self.assertGreater(meta["duration_seconds"], 0)
        self.assertEqual(meta["channels"], 1)
        self.assertEqual(meta["sample_rate"], 22050)
        self.assertGreater(len(meta["sha256"]), 0)

        # 3. Check transcript
        transcript = payload["transcript"]
        self.assertGreater(len(transcript), 0)
        for seg in transcript:
            self.assertIn("start", seg)
            self.assertIn("end", seg)
            self.assertIn("text", seg)
            self.assertIn("emotion", seg)
            self.assertIn("confidence", seg)

        # 4. Check chapters
        chapters = payload["chapters"]
        self.assertGreaterEqual(len(chapters), 2)
        for ch in chapters:
            self.assertIn("start", ch)
            self.assertIn("end", ch)
            self.assertIn("title", ch)
            self.assertIn("emotion", ch)
            self.assertIn("text", ch)
            self.assertGreater(len(ch["title"]), 0)
            self.assertNotEqual(ch["title"].lower(), ch["text"].lower())

        # 5. Check tone summary
        tone = payload["tone_summary"]
        self.assertIn("dominant_emotion", tone)
        self.assertIn("emotion_distribution", tone)
        self.assertIn("average_confidence", tone)
        self.assertGreater(tone["average_confidence"], 0.0)

    def test_caching_behavior(self):
        from src.pipeline import compute_file_hash, process_audio

        payload_1 = process_audio(
            self.sample_path,
            use_cache=True,
            cache_dir=self.test_cache_dir,
        )
        file_hash = compute_file_hash(self.sample_path)
        cache_path = os.path.join(self.test_cache_dir, f"{file_hash}.json")
        self.assertTrue(os.path.exists(cache_path), "Cache file was not created")

        # Second call should load from cache
        payload_2 = process_audio(
            self.sample_path,
            use_cache=True,
            cache_dir=self.test_cache_dir,
        )
        self.assertEqual(payload_1["metadata"]["sha256"], payload_2["metadata"]["sha256"])
        self.assertEqual(len(payload_1["chapters"]), len(payload_2["chapters"]))

    def test_error_handling(self):
        from src.pipeline import process_audio

        # Missing file
        with self.assertRaises(FileNotFoundError):
            process_audio("non_existent_file.wav")

        # Unsupported format
        dummy_txt = os.path.join(self.test_cache_dir, "test.txt")
        with open(dummy_txt, "w") as f:
            f.write("hello")

        with self.assertRaises(ValueError):
            process_audio(dummy_txt)

    def test_pipeline_aliases(self):
        from src.pipeline import analyze_podcast, process_audio, run_pipeline

        self.assertIs(analyze_podcast, process_audio)
        self.assertIs(run_pipeline, process_audio)


if __name__ == "__main__":
    unittest.main()
