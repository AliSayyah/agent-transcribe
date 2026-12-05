---
name: transcribe
description: Transcribe local audio, video, or voice notes with multilingual Whisper. Use when asked to turn recordings into text or extract tasks, decisions, or summaries from them, including Persian WhatsApp exports. Not for text-to-speech or accessing a messaging account.
---

# Transcribe local recordings

1. Use only the files or folders the user identifies. For a chat export, inventory its recordings and read the accompanying text only if it helps interpret the request. Match voice notes by filename, order, and timestamp. Do not assume missing attachments were reviewed.
2. Run the bundled script from this skill directory. Use `--language fa` for known Persian audio. Omit the language for detection. A directory includes only supported media files immediately inside it.
   ```bash
   uv run --script scripts/transcribe.py --language fa --format json /path/to/recordings
   ```
   The installed `agent-transcribe` command runs the same script. First use may download dependencies and model weights. Audio stays local to the transcription process. Do not switch to a remote transcription provider without the user's approval.
3. Check each file's result and any failures. JSON has clip-relative segment times and decoder diagnostics. Low-confidence text, names, numbers, and commitments need verification. For targeted rechecks, try a larger model or an explicit language if the first pass used detection. Do not treat agreement between machine passes as human verification.
4. Return the requested result. For task extraction, distinguish explicit requests, suggestions, decisions, and open questions. Use chat replies to clarify who said what, and cite filenames or times for important or uncertain items. Mark unclear amounts or missing context instead of guessing. Do not echo incidental contact details or IDs. Do not implement the extracted tasks unless asked.
