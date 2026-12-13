#!/usr/bin/env bash
# Usage: tools/finish_video.sh "<rendered file.mp4>" <slug>
# Loudness-normalises a fresh render (-14 LUFS, the level used for every reel) and copies it to videos/<slug>.mp4
set -e
SRC="$1"; SLUG="$2"; REPO="$(cd "$(dirname "$0")/.." && pwd)"
ffmpeg -v error -y -i "$SRC" -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -c:a aac -b:a 256k -movflags +faststart "$REPO/videos/$SLUG.mp4"
echo "-> videos/$SLUG.mp4 ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$REPO/videos/$SLUG.mp4")s)"
