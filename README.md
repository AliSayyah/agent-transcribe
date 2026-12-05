# agent-transcribe

Turn voice notes and recordings into transcripts or tasks with your coding agent.
The companion to [agent-listen](https://github.com/AliSayyah/agent-listen) works
in the opposite direction: audio in, text out.

Whisper runs on your CPU through Faster Whisper. No account or API key is
required. First use downloads dependencies and model weights. The CLI does not
upload recordings. If you ask an agent to summarize a transcript, the agent
may process the text in its own service.

## Install

You need Git, Bash, [uv](https://docs.astral.sh/uv/), and
[FFmpeg](https://ffmpeg.org/).

```sh
git clone https://github.com/AliSayyah/agent-transcribe.git
cd agent-transcribe
./install.sh
agent-transcribe --check
```

The installer links `agent-transcribe` into `~/.local/bin` and the skill into
`~/.agents/skills/transcribe` for Codex and `~/.claude/skills/transcribe` for
Claude Code. Put `~/.local/bin` on your PATH or use the full command path.
Keep the checkout in place. To update, pull changes in that checkout.

For a separate Claude Code profile, use its config directory when installing.
For example, `CLAUDE_CONFIG_DIR="/path/to/claude-config" ./install.sh`. Use
`--no-codex` or `--no-claude` to skip either skill link. Override the command
directory with `AGENT_TRANSCRIBE_BIN` or the Codex skills directory with
`AGENT_TRANSCRIBE_CODEX_SKILLS`. To remove the links, use
`./install.sh --uninstall` with the same profile settings and options. The
checkout and caches remain in place.

## Use

In Codex, invoke `$transcribe`. In Claude Code, invoke `/transcribe`. For example:

> Transcribe the Persian voice notes in this exported WhatsApp folder and
> extract the website requests. Flag unclear amounts.

The CLI produces the transcript. The agent extracts the tasks and can use the
chat export for context. The CLI also works on its own:

```sh
agent-transcribe --language fa "voice note.ogg"
agent-transcribe --language fa --format json ./whatsapp-export > transcript.json
agent-transcribe --model medium --language fa "unclear note.ogg"
UV_OFFLINE=1 agent-transcribe --offline --language fa "voice note.ogg"
```

Omit `--language` for automatic detection. The default `small` model is faster
than `medium` on CPU, but confirm names, amounts, and other consequential details
against the source. Offline mode requires the dependencies and selected model
to be cached, or a local model directory passed to `--model`.

Directory inputs scan one level and skip non-media files. Transcript data goes
to stdout. Progress goes to stderr. JSON output contains one result per input
with clip-relative timestamps or an error. A media failure returns exit code 1
and preserves successful results. A setup or usage failure returns exit code 2.
