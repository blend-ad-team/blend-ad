#!/bin/bash
# Usage: run_codex.sh <workspace> <prompt-name-without-.txt>
# Runs one prompt with Codex (GPT) inside the isolated workspace.
WS="$1"
NAME="$2"
mkdir -p "$WS/logs"
codex exec -C "$WS" -s workspace-write --skip-git-repo-check -m gpt-6-astra \
  -o "$WS/logs/$NAME.last.txt" - < "$WS/prompts/$NAME.txt" > "$WS/logs/$NAME.log" 2>&1
echo "$NAME exit=$?"
