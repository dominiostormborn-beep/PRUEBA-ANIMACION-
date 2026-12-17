#!/usr/bin/env bash
# Pipeline para episodios del motor v2 (gomi.py): render 3D -> post 2D -> audio -> mp4 vertical.
# Uso: ./make_episode.sh ep02_montana.py pelea_gomitas_02 [carpeta_trabajo] [resolucion 0-1] [samples]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
EP="$1"
NAME="$2"
WORK="${3:-$HERE/work/$NAME}"
RES="${4:-0.6667}"
SAMPLES="${5:-28}"
mkdir -p "$WORK"
cd "$WORK"
python3 "$HERE/$EP" --out frames --res "$RES" --samples "$SAMPLES" --skip-existing
python3 "$HERE/post_fx.py" frames post
python3 "$HERE/sfx.py" frames/post.json audio.wav
mkdir -p "$HERE/output"
ffmpeg -y -framerate 30 -i post/%04d.png -i audio.wav \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high \
  -c:a aac -b:a 192k -shortest -movflags +faststart \
  "$HERE/output/$NAME.mp4"
echo "Listo: $HERE/output/$NAME.mp4"
