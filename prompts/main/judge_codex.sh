#!/bin/bash
# GPT 판정 1편: judge_codex.sh <work_root> <V###>  → <work_root>/<V###>/last.txt, run.log
D="$1/$2"
codex exec -C "$D" -s read-only --skip-git-repo-check -m gpt-6-astra \
  -o "$D/last.txt" - < "$D/prompt.txt" > "$D/run.log" 2>&1
echo "$2 exit=$?"
