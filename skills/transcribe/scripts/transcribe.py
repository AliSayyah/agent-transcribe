#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10,<3.15"
# dependencies = ["faster-whisper==1.2.1", "numpy>=1.26,<3"]
# ///

"""Transcribe local media with Whisper without uploading audio."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

MEDIA_EXTENSIONS = {
    ".aac", ".aiff", ".amr", ".flac", ".m4a", ".m4b", ".mkv", ".mov",
    ".mp3", ".mp4", ".oga", ".ogg", ".opus", ".wav", ".webm", ".wma",
}


def collect_media(inputs):
    files = []
    for path in inputs:
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            matches = sorted(
                p for p in path.iterdir()
                if p.is_file() and p.suffix.lower() in MEDIA_EXTENSIONS
            )
            if not matches:
                raise ValueError(f"No supported media files in {path}")
            files.extend(matches)
        else:
            raise ValueError(f"Not a file or directory: {path}")
    return list(dict.fromkeys(p.resolve() for p in files))


def transcribe_file(model, path, language):
    import numpy as np

    # Decode in FFmpeg to avoid PyAV API compatibility differences.
    proc = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
            "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1",
        ],
        capture_output=True,
        check=False,
    )
    if proc.returncode:
        raise ValueError(proc.stderr.decode(errors="replace").strip() or "FFmpeg failed")
    if not proc.stdout:
        raise ValueError("No audio samples")
    audio = np.frombuffer(proc.stdout, dtype="<f4")
    segments, info = model.transcribe(
        audio, language=language, beam_size=5, condition_on_previous_text=False,
    )
    return {
        "path": str(path),
        "language": info.language,
        "duration": round(info.duration, 3),
        "segments": [
            {
                "start": round(s.start, 3),
                "end": round(s.end, 3),
                "text": s.text.strip(),
                "avg_logprob": round(s.avg_logprob, 3),
                "no_speech_prob": round(s.no_speech_prob, 3),
            }
            for s in segments if s.text.strip()
        ],
    }


def timestamp(seconds):
    millis = round(seconds * 1000)
    minutes, millis = divmod(millis, 60_000)
    seconds, millis = divmod(millis, 1000)
    return f"{minutes:02d}:{seconds:02d}.{millis:03d}"


def render_text(results):
    blocks = []
    for item in results:
        lines = [item["path"]]
        if "error" in item:
            lines.append(f"[Error] {item['error']}")
        elif not item["segments"]:
            lines.append("[No speech transcribed]")
        else:
            lines.extend(
                f"[{timestamp(s['start'])}–{timestamp(s['end'])}] {s['text']}"
                for s in item["segments"]
            )
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="*", type=Path, help="Media files or directories")
    parser.add_argument("--language", help="Language code, e.g. fa or en. Default: detect.")
    parser.add_argument("--model", default="small", help="Model name or local model directory")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--offline", action="store_true", help="Use cached or local model only")
    parser.add_argument("--check", action="store_true", help="Check FFmpeg and load the model")
    args = parser.parse_args(argv)
    if args.check == bool(args.inputs):
        parser.error("Provide media inputs or use --check without inputs")
    if not shutil.which("ffmpeg"):
        parser.exit(2, "FFmpeg is missing. Install it and add it to PATH.\n")
    try:
        paths = collect_media(args.inputs)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    try:
        from faster_whisper import WhisperModel

        model = WhisperModel(
            args.model, device="cpu", compute_type="int8",
            local_files_only=args.offline,
        )
    except Exception as exc:
        parser.exit(2, f"Could not load Whisper model {args.model!r}: {exc}\n")
    if args.check:
        print(f"FFmpeg found. Whisper model {args.model!r} loaded on CPU.")
        return 0
    results = []
    failed = False
    for i, path in enumerate(paths, start=1):
        print(f"[{i}/{len(paths)}] {path.name}", file=sys.stderr, flush=True)
        try:
            results.append(transcribe_file(model, path, args.language))
        except Exception as exc:
            failed = True
            results.append({"path": str(path), "error": str(exc)})
    print(json.dumps(results, ensure_ascii=False, indent=2)
          if args.format == "json" else render_text(results))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
