#!/usr/bin/env bash
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
bin=${AGENT_TRANSCRIBE_BIN:-"$HOME/.local/bin"}
codex=${AGENT_TRANSCRIBE_CODEX_SKILLS:-"$HOME/.agents/skills"}
claude=${CLAUDE_CONFIG_DIR:-"$HOME/.claude"}/skills
install_codex=true
install_claude=true
uninstall=false

for arg in "$@"; do
    case "$arg" in
        --no-codex) install_codex=false ;;
        --no-claude) install_claude=false ;;
        --uninstall) uninstall=true ;;
        -h|--help)
            echo "Usage: ./install.sh [--no-codex] [--no-claude] [--uninstall]"
            exit 0 ;;
        *) echo "Unknown option: $arg" >&2; exit 2 ;;
    esac
done

sources=("$repo/skills/transcribe/scripts/agent-transcribe")
paths=("$bin/agent-transcribe")
if "$install_codex"; then sources+=("$repo/skills/transcribe"); paths+=("$codex/transcribe"); fi
if "$install_claude"; then sources+=("$repo/skills/transcribe"); paths+=("$claude/transcribe"); fi

if ! "$uninstall"; then
    for command in uv ffmpeg; do
        if ! command -v "$command" >/dev/null; then
            echo "Required command not found: $command" >&2
            exit 1
        fi
    done
fi

# Check all destinations before changing any of them.
for i in "${!paths[@]}"; do
    path=${paths[i]}
    if [[ -L $path && $(readlink "$path") == "${sources[i]}" ]]; then
        continue
    fi
    if [[ -e $path || -L $path ]]; then
        echo "Not managed by this checkout: $path" >&2
        exit 1
    fi
done

for i in "${!paths[@]}"; do
    path=${paths[i]}
    if "$uninstall"; then
        if [[ -L $path ]]; then unlink "$path"; fi
    else
        mkdir -p -- "$(dirname "$path")"
        if [[ ! -L $path ]]; then ln -s -- "${sources[i]}" "$path"; fi
        printf '%s\n' "$path"
    fi
done
