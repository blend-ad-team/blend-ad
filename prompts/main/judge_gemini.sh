#!/bin/bash
# Gemini 판정 1편: judge_gemini.sh <work_root> <V###> → <work_root>/<V###>/out.json, err.log
# 인증: ~/.gemini/.env 의 GEMINI_API_KEY (settings.json selectedType=gemini-api-key). Node는 ~/.local/node.
export PATH=~/.local/node/bin:$PATH
D="$1/$2"; cd "$D" || exit 1
P=$(cat prompt.txt)
gemini -m gemini-3.8-flash -p "$P" -o json > out.json 2> err.log
echo "$2 exit=$?"
