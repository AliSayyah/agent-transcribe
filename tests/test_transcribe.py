import importlib.util
from pathlib import Path
import tempfile
import unittest

script = Path(__file__).resolve().parents[1] / "skills/transcribe/scripts/transcribe.py"
spec = importlib.util.spec_from_file_location("transcribe", script)
transcribe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transcribe)


class MediaInputsTest(unittest.TestCase):
    def test_directory_filters_sorts_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            first = root / "01 voice.OGG"
            second = root / "02 voice.opus"
            for path in (first, second, root / "chat.txt"):
                path.touch()
            nested = root / "nested"
            nested.mkdir()
            (nested / "ignored.wav").touch()
            self.assertEqual(transcribe.collect_media([root, first]), [first, second])

    def test_empty_directory_and_missing_input_are_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in (root, root / "missing.ogg"):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    transcribe.collect_media([path])


class TranscriptTest(unittest.TestCase):
    def test_text_formats_persian_and_reports_per_file_errors(self):
        results = [
            {"path": "voice.ogg", "segments": [
                {"start": 59.9998, "end": 60.125, "text": "سلام"},
            ]},
            {"path": "silence.wav", "segments": []},
            {"path": "broken.ogg", "error": "No audio samples"},
        ]
        output = transcribe.render_text(results)
        self.assertIn("[01:00.000–01:00.125] سلام", output)
        self.assertIn("silence.wav\n[No speech transcribed]", output)
        self.assertIn("broken.ogg\n[Error] No audio samples", output)


if __name__ == "__main__":
    unittest.main()
