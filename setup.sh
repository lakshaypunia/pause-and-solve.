#!/usr/bin/env bash
# One-time setup for rendering (Linux / Claude cloud sandbox). Needs python3, ffmpeg, gcc.
set -e
cd "$(dirname "$0")"
python3 -m pip install -q -r requirements.txt 2>/dev/null || python3 -m pip install -q --break-system-packages -r requirements.txt
command -v ffmpeg >/dev/null || { echo "ffmpeg is required (apt-get install ffmpeg)"; exit 1; }
gcc -O3 -march=native -ffast-math -o generators/tetris/jelly generators/tetris/jelly.c -lm && echo "built tetris/jelly"
echo "setup ok"
