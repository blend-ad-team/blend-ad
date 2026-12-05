#!/bin/bash
# 발표용: 더블클릭하면 라이브 데모 서버를 켜고 브라우저를 연다. 창을 닫으면 서버도 꺼진다.
cd "$(dirname "$0")/../.."
[ -d demo/live/ws ] || python3 demo/live/setup_ws.py .
(sleep 1.5; open "http://localhost:8765") &
python3 demo/live/server.py
