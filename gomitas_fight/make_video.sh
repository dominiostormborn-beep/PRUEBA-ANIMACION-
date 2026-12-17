#!/usr/bin/env bash
# Pipeline completo: render 3D -> post 2D -> audio -> mp4 vertical para TikTok
# Uso: ./make_video.sh [carpeta_trabajo] [resolucion 0-1] [samples]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${1:-$HERE/work}"
RES="${2:-0.6667}"
SAMPLES="${3:-28}"
mkdir -p "$WORK"
cd "$WORK"
python3 "$HERE/fight.py" --out frames --res "$RES" --samples "$SAMPLES" --skip-existing
python3 "$HERE/post.py" frames post
python3 "$HERE/audio.py" frames/post.json audio.wav
mkdir -p "$HERE/output"
ffmpeg -y -framerate 30 -i post/%04d.png -i audio.wav \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high \
  -c:a aac -b:a 192k -shortest -movflags +faststart \
  "$HERE/output/pelea_gomitas_01.mp4"
echo "Listo: $HERE/output/pelea_gomitas_01.mp4"
