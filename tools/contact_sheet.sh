#!/usr/bin/env bash
# Usage: tools/contact_sheet.sh video.mp4 out.png [frames e.g. "0 15 30 60"]
# Quick visual check: tiles the chosen frames side by side at 270px wide.
set -e
V="$1"; OUT="$2"; FR="${3:-0 15 30 60}"
SEL=$(for f in $FR; do printf "eq(n\\\\,%s)+" "$f"; done); SEL="${SEL%+}"
N=$(echo $FR | wc -w)
ffmpeg -v error -y -i "$V" -vf "select='$SEL',scale=270:-1,tile=${N}x1" -frames:v 1 -fps_mode vfr "$OUT"
echo "$OUT"
